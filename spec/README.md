## Domain Knowledge Pack (DKP)

**Pitch:** Curated knowledge is expensive to produce (ingest, chunk, entities, notes). DKP turns a finished **pack** into a **priced, hash-committed listing** on Cardano. Buyers **pay on-chain**; artifacts stay **off-chain** and are checked against `content_hash`.

This is **settlement + integrity** for a knowledge marketplace (DeFi-adjacent access to digital goods), not full content storage on-chain.

### How it works

| Step | What happens |
|------|----------------|
| **Build** | Off-chain pack (manifest + notes / graph / …), e.g. `app/demos/sample-pack/` |
| **Hash** | SHA-256 of the canonical pack body → `content_hash` (32 bytes) |
| **Register** | Lock min-ADA + `PackListing` datum at the `pack_listing` script |
| **Buy** | Spend the listing; pay **≥ price** lovelace to the **publisher** |
| **Cancel** | Publisher signs and withdraws the listing |
| **Deliver** | Seller / app releases files; buyer re-hashes to verify |

On-chain datum fields: `pack_id`, `content_hash`, `price`, `publisher` (VKH), `license_code`.

Details: [`spec/protocol.md`](spec/protocol.md).

### Verify on-chain (Aiken)

```bash
cd on-chain
aiken check
# giftcard scaffold (5) + pack_listing Buy/Cancel (4) → 9 passed
aiken build   # blueprint / plutus.json for off-chain
```

Product validator: **`pack_listing`** (spend). The **giftcard** example is scaffold/CI only, not the DKP business path.

### Verify off-chain (PyCardano builders)

Use the **project venv** (not conda base); `cbor2` must stay on **5.x** (`>=5.6.5,<6`).

```bash
cd off-chain
source .venv/bin/activate   # or your cardano-init venv
pip install -e .            # once; needs pyproject.toml
PYTHONPATH=src python -m dkp.demo_today
```

Expected output includes:

- blueprint path + `pack_listing` validator title  
- script hash + testnet script address (`addr_test1…`)  
- **sample-pack** `content_hash`  
- datum / Buy / Cancel redeemer CBOR (sanity)

Register tx assembly is stubbed (`tx_register`); live submit needs a funded wallet + chain context (devnet).

### Business angle

- **Publisher:** monetizes curation and compute spent on ingestion.  
- **Buyer:** pays ADA for access; can verify integrity via `content_hash`.  
- **Open packs:** same pipeline with `price = 0` or public mirror; chain still anchors provenance.

### Non-goals (MVP)

- Storing full documents on-chain  
- Automatic off-chain delivery gateway  
- License enforcement beyond the `license_code` tag  

### One-line summary

*Cardano settles paid access to off-chain Domain Knowledge Packs; Aiken `pack_listing` commits price + content hash; PyCardano builds datums and script addresses for register/buy/cancel.*
