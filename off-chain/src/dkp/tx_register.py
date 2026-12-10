# off-chain/src/dkp/tx_register.py

from __future__ import annotations

from pathlib import Path

from pycardano import (
    Address,
    AlonzoMetadata,
    AuxiliaryData,
    Metadata,
    Network,
    TransactionBuilder,
    TransactionOutput,
    Value,
)

from dkp.addresses import network_from_name, pack_listing_script_address
from dkp.blueprint import default_blueprint_path, pack_listing_script
from dkp.pack_listing import PackListing, build_pack_listing


def build_register_tx(
    *,
    publisher_address: Address,
    listing: PackListing,
    listing_lovelace: int = 3_000_000,
    network: str = "testnet",
    blueprint_path: Path | None = None,
    metadata_label: int = 674,  # CIP-20-ish free text; optional
    pack_title: str | None = None,
):
    """
    Build an unsigned Register transaction:
      publisher → script UTxO (min ADA + inline PackListing datum)

    Caller must attach publisher inputs + sign + submit via chain context.
    """
    net = network_from_name(network)
    script = pack_listing_script(blueprint_path or default_blueprint_path())
    script_addr = pack_listing_script_address(
        network=network, blueprint_path=blueprint_path
    )

    builder = TransactionBuilder(net)
    # Inputs: added by caller once they have a ChainContext / UTxOs
    # builder.add_input_address(publisher_address)

    datum = listing  # PlutusData
    builder.add_output(
        TransactionOutput(
            address=script_addr,
            amount=listing_lovelace,
            datum=datum,
            # script= optional reference; not required to lock at script addr
        )
    )

    if pack_title:
        aux = AuxiliaryData(
            AlonzoMetadata(
                metadata=Metadata({metadata_label: {"DKP": pack_title}})
            )
        )
        builder.auxiliary_data = aux

    return {
        "builder": builder,
        "script_address": str(script_addr),
        "listing": listing,
        "listing_lovelace": listing_lovelace,
        "network": network,
        "note": "Add publisher UTxO inputs, build/sign with payment key, submit.",
    }


def demo_register_listing(
    *,
    pack_id: str = "demo-pack-1",
    content_hash: bytes | None = None,
    price: int = 2_000_000,
    publisher_vkh: bytes | None = None,
    license_code: str = "CC-BY-4.0",
) -> PackListing:
    return build_pack_listing(
        pack_id=pack_id,
        content_hash=content_hash or bytes(32),
        price=price,
        publisher=publisher_vkh or bytes(28),
        license_code=license_code,
    )