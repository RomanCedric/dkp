# Protocol specification

This folder holds the **specification** of dkp: what the protocol
does and why it is safe, written as plain text (Markdown) for people to read.
Nothing in it is executed or built.

Use it to design a change before writing validators, and to review changes
against: if the code and the spec disagree, one of them is wrong.

## Conventions

- One document per protocol or feature (e.g. `giftcard.md`). Add new ones next
  to it and list them below.
- Each document describes **actors**, **assets**, **validators** (parameters,
  datum, redeemer, and the rules they enforce), **transactions** (inputs,
  outputs, mint), and the **invariants** the protocol must keep.
- Keep the spec in step with the code: a pull request that changes a validator
  updates its spec in the same change.
- Formal, machine-checked specifications belong to the formal-methods
  component, not here. This folder is the human-readable source of intent.

## Documents

- [`giftcard.md`](giftcard.md): the gift-card example protocol shipped with the
  generated project. Replace it with your own protocol's spec.

## Protocol
Register: lock min-ADA + PackListing datum at pack_listing.
Buy: spend listing and pay ≥ price to publisher.
Cancel: publisher signature.
Content stays off-chain; content_hash is the commitment.



**Business one-liner:** 
DKP turns expensive document ingest into a sellable asset: the pack lives off-chain; Cardano stores the content hash, license, and settles pay-per-access so publishers get paid and agents don’t re-ingest.
