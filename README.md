# DKP — Domain Knowledge Packs on Cardano

**Pitch:** Ingesting documents into agent-ready knowledge is expensive.
DKPs are versioned, licensed packs (manifest + cards/sections/entities).
Cardano records **provenance + payment**; content stays off-chain.

## Stack
- On-chain: Aiken
- Off-chain: PyCardano (uv)
- Devnet: Yaci DevKit

## Quick start
```bash
cardano-init doctor
just build
# optional e2e (requires Docker):
just -f devnet/Justfile dev   # wait until healthy
just test
```

## Demo (hackathon)
1. Register pack manifest hash + price on-chain
2. Pay ADA for access
3. Off-chain gateway verifies payment → serves pack artifacts

## License
Apache-2.0 (or whatever you choose)
