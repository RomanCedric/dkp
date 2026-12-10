# off-chain/src/dkp/addresses.py

from __future__ import annotations

from pathlib import Path

from pycardano import (
    Address,
    Network,
    ScriptHash,
)

from dkp.blueprint import default_blueprint_path, pack_listing_script_hash

def network_from_name(name: str = "testnet") -> Network:
    n = (name or "testnet").lower()
    if n in ("mainnet", "main"):
        return Network.MAINNET
    # preview, preprod, devnet, testnet → testnet bit
    return Network.TESTNET

def pack_listing_script_address(
    *,
    network: str = "testnet",
    blueprint_path: Path | None = None,
) -> Address:
    h: ScriptHash = pack_listing_script_hash(blueprint_path or default_blueprint_path())
    return Address(h, network=network_from_name(network))

def pack_listing_address_bech32(network: str = "testnet") -> str:
    return str(pack_listing_script_address(network=network))