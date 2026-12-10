from dkp.addresses import pack_listing_address_bech32
from dkp.blueprint import default_blueprint_path, find_validator, load_blueprint, pack_listing_script_hash
from dkp.pack_listing import build_pack_listing, build_redeemer, listing_to_cbor_hex
from dkp.tx_buy import buy_redeemer_cbor_hex

def main():
    path = default_blueprint_path()
    bp = load_blueprint(path)
    v = find_validator(bp, "pack_listing")
    print("=== DKP off-chain demo ===")
    print("blueprint:", path)
    print("validator:", v.get("title"))
    print("script_hash:", pack_listing_script_hash(path))
    print("script_addr:", pack_listing_address_bech32("testnet"))
    listing = build_pack_listing(
        pack_id="demo-pack-1",
        content_hash="0a5e24a1ddbdfc25f44515917714c5ca0a0911ba1238532e92a0f8165c9577b3",
        price=2_000_000,
        publisher=bytes(28),
    )
    print("datum_cbor_len:", len(listing_to_cbor_hex(listing)))
    print("redeemer_buy:", buy_redeemer_cbor_hex()[:32], "...")
    print("redeemer_cancel:", build_redeemer("cancel").to_cbor_hex()[:32], "...")
    print("ok")

if __name__ == "__main__":
    main()