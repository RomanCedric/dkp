# DKP protocol (Domain Knowledge Pack)

## Goal

Publish a **content commitment** and a **price** on Cardano.  
Buyers **pay on-chain**; sellers **deliver off-chain** artifacts (manifest + notes + optional graph) whose hash matches the commitment.

This is **settlement + integrity**, not full content storage on-chain.

Preferred narrative for evaluation: **DeFi-adjacent knowledge marketplace** — paid access to curated packs, with verifiable hash.

---

## Roles

| Role | Responsibility |
|------|----------------|
| **Publisher** | Builds a pack off-chain, hashes it, locks a **listing** UTxO with price + hash |
| **Buyer** | Pays ≥ price to publisher; gains the right to obtain the pack off-chain |
| **Index / app** (off-chain) | Serves files only after observing a valid Buy (or after local demo trust) |

---

## Off-chain artifact

A **pack** is a directory (or archive) containing at least:

- `manifest.json` — pack metadata (id, title, license, counts, policy snapshot)
- Content files (notes, cards, optional graph export, …)
- Stable **canonical encoding** used for hashing (see below)

### Content hash

- Algorithm: **SHA-256**
- Input: bytes of the **canonical pack body** (document in your off-chain exporter; e.g. sorted manifest fields + listed artifact digests, or a deterministic zip)
- On-chain field: `content_hash` as **32 raw bytes** (not hex string)

Hex may appear in UIs and YAML; validators see **bytes**.

---

## On-chain component

### Validator

- Module / validator: **`pack_listing`** (Aiken)
- Script purpose: **spend** only (no mint required for MVP)
- Gift-card example validators remain in the repo for CI / scaffold; **they are not the DKP product path**

### Datum: `PackListing`

| Field | Type (logical) | Meaning |
|-------|----------------|---------|
| `pack_id` | bytes | Short stable id (UTF-8 or app-defined) |
| `content_hash` | bytes (32) | SHA-256 of canonical pack |
| `price` | integer | Lovelace the buyer must pay the publisher |
| `publisher` | bytes (VKH) | Payment key hash of the seller |
| `license_code` | bytes | Short license tag (e.g. `CC-BY-4.0`) |

### Redeemer: `Action`

- `Buy` — purchase path  
- `Cancel` — publisher withdraws the listing  

---

## Flows

### 1. Register (list a pack)

**Off-chain**

1. Build pack directory / export DKP from ai-dev (or fixture `app/demos/sample-pack/`).
2. Compute `content_hash`.
3. Choose `price` (lovelace) and `pack_id`.

**On-chain**

1. Publisher creates a UTxO at the **`pack_listing` script address**.
2. UTxO carries **inline datum** `PackListing { … }` and at least the minimum ADA required by the ledger.
3. No special redeemer: this is a normal pay-to-script output.

**Result:** Listing is public; anyone can read hash + price + publisher.

### 2. Buy

**On-chain** (single transaction)

1. **Spend** the listing UTxO at `pack_listing`.
2. Redeemer: **`Buy`**.
3. Validator checks: some transaction **output** pays **≥ `price`** lovelace to an address whose **payment credential** is **`publisher`** (VerificationKey hash).
4. Listing UTxO is consumed (removed).

**Off-chain**

1. Buyer (or indexer) observes the Buy tx.
2. Seller or gateway releases pack files whose hash matches `content_hash`.
3. Buyer may re-hash locally to verify.

**MVP note:** Delivery can be “files already in `sample-pack` + hash check” without a live HTTP gateway.

### 3. Cancel

**On-chain**

1. **Spend** the listing UTxO.
2. Redeemer: **`Cancel`**.
3. Validator checks: **`publisher`** appears in **`extra_signatories`**.
4. Publisher reclaims the listing min-ADA (and any value on that UTxO).

---

## Invariants (validator)

| Redeemer | Must hold |
|----------|-----------|
| `Buy` | `price >= 0` and ≥ `price` lovelace paid to `publisher` |
| `Cancel` | `publisher` ∈ `tx.extra_signatories` |

Not checked on-chain in MVP (acceptable for demo):

- Buyer identity beyond payment
- That off-chain files were actually delivered
- License enforcement beyond the stored `license_code` tag
- Double-sell of the *same* listing (listing is spent once; republish = new listing UTxO)

---

## Relation to gift-card scaffold

`giftcard` mint/redeem shows **one-shot NFT + locked value**.  

DKP **does not** use that path for the product:

| Gift-card | DKP pack_listing |
|-----------|------------------|
| Bearer NFT unlocks locked assets | **Payment** unlocks **off-chain** access |
| Burn token to redeem | **Buy** pays publisher; listing closes |
| Value is the locked UTxO | Value is the **knowledge pack** (hash-committed) |

Optional future: mint an **access receipt** NFT on Buy (gift-card-style policy). Out of scope for MVP.

---

## Blueprint / build

```bash
cd on-chain
aiken check    # unit tests (giftcard + pack_listing)
aiken build    # writes blueprint (e.g. plutus.json under build/)
```

Off-chain code should read the compiled **`pack_listing`** spend validator from the blueprint produced by `aiken build` (exact path depends on cardano-init layout).

---

## Off-chain (PyCardano) responsibilities

1. Serialize `PackListing` datum to match Aiken field order / CBOR conventions.
2. Derive script address from blueprint.
3. **Register:** build tx → script output + datum.
4. **Buy:** spend listing + payment output to publisher.
5. **Cancel:** spend listing + publisher signature set.
6. Hash helper: same canonical bytes as export tool / sample-pack.

Integration tests may use Yaci devnet when port **8080** (or configured indexer URL) is free.

---

## Demo script for judges (happy path)

1. Show `sample-pack/` + printed `content_hash`.
2. Register listing on devnet (or documented simulated tx if devnet skipped).
3. Run `aiken check` — highlight `pack_listing` Buy/Cancel tests.
4. Explain business: publisher monetizes curation; buyer pays ADA; integrity via hash.

---

## Non-goals (MVP)

- Storing full notes/HTML on-chain  
- Automated streaming payment per token  
- Cross-chain bridges  
- Legal license enforcement on-chain  

---

## One-line summary

*Aiken `pack_listing` locks a priced hash commitment; Buy pays the publisher and consumes the listing; Cancel lets the publisher withdraw; pack bytes stay off-chain and are verified by `content_hash`.*
