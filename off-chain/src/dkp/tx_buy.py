# off-chain/src/dkp/tx_buy.py

"""
Buy (unsigned skeleton):

1. Input: listing UTxO at pack_listing (with PackListing datum)
2. Redeemer: Buy()
3. Output: >= listing.price lovelace to publisher payment address
4. Change back to buyer

Full implementation needs:
- ChainContext (BlockFrost / Ogmios / Yaci)
- Resolve listing UTxO by script address + datum match
- publisher Address from VKH + network
"""

from dkp.pack_listing import build_redeemer

def buy_redeemer_cbor_hex() -> str:
    return build_redeemer("buy").to_cbor_hex()