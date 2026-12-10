"""python -m dkp.cli_pack_listing  (adjust module path)"""

from __future__ import annotations

from pathlib import Path

from dkp.blueprint import find_validator, load_blueprint, pack_listing_script_hash
from dkp.pack_listing import (
    build_pack_listing,
    build_redeemer,
    content_hash_from_manifest,
    content_hash_hex,
    listing_to_cbor_hex,
    redeemer_to_cbor_hex,
)


def main() -> None:
    # Demo publisher VKH (28 zero bytes) — replace with real payment vkh hex
    publisher = bytes(28)
    sample = Path("app/demos/sample-pack/manifest.json")
    if not sample.is_file():
        sample = Path("../app/demos/sample-pack/manifest.json")

    if sample.is_file():
        digest = content_hash_from_manifest(sample)
        print("content_hash", content_hash_hex(digest))
    else:
        digest = bytes(32)
        print("content_hash (zeros — no sample manifest)", content_hash_hex(digest))

    listing = build_pack_listing(
        pack_id="demo-pack-1",
        content_hash=digest,
        price=2_000_000,
        publisher=publisher,
        license_code="CC-BY-4.0",
    )
    print("datum cbor hex (head):", listing_to_cbor_hex(listing)[:64], "...")
    print("redeemer Buy:", redeemer_to_cbor_hex(build_redeemer("buy")))
    print("redeemer Cancel:", redeemer_to_cbor_hex(build_redeemer("cancel")))

    try:
        bp = load_blueprint()
        v = find_validator(bp, "pack_listing")
        print("blueprint validator:", v.get("title"))
        print("script hash:", pack_listing_script_hash())
    except Exception as e:
        print("blueprint:", type(e).__name__, e)


if __name__ == "__main__":
    main()