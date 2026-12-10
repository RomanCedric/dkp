# DKP protocol

## Problem
Curated agent knowledge packs are costly to produce. Need provenance + payment
without putting corpora on-chain.

## Roles
- Publisher: creates pack off-chain, registers hash + price
- Buyer / agent: pays ADA, receives off-chain access
- Script: enforces price and ties payment to pack_id + content_hash

## Datum
pack_id, content_hash, price, publisher, license_code

## Flows
1. Register listing
2. Buy access
3. Off-chain delivery (gateway checks Buy tx)

## Revenue
Price set by publisher; optional protocol fee output in Buy.