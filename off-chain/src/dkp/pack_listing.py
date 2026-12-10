"""DKP pack_listing datum / redeemer (must match on-chain/validators/pack_listing.ak)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Union

from pycardano import (
    PlutusData,
    RawPlutusData,
)

# --- Plutus types (constructor order = Aiken declaration order) ---------------

@dataclass
class PackListing(PlutusData):
    """Inline datum on the listing UTxO."""

    CONSTR_ID = 0

    pack_id: bytes
    content_hash: bytes  # 32-byte sha256
    price: int  # lovelace
    publisher: bytes  # 28-byte verification key hash
    license_code: bytes


@dataclass
class Buy(PlutusData):
    CONSTR_ID = 0


@dataclass
class Cancel(PlutusData):
    CONSTR_ID = 1


Action = Union[Buy, Cancel]


# --- builders -----------------------------------------------------------------

def _as_bytes(value: str | bytes, *, hex_ok: bool = False) -> bytes:
    if isinstance(value, bytes):
        return value
    s = value.strip()
    if hex_ok and len(s) == 64 and all(c in "0123456789abcdefABCDEF" for c in s):
        return bytes.fromhex(s)
    return s.encode("utf-8")


def build_pack_listing(
    *,
    pack_id: str | bytes,
    content_hash: str | bytes,
    price: int,
    publisher: str | bytes,
    license_code: str | bytes = b"CC-BY-4.0",
) -> PackListing:
    """
    Build datum for Register.

    content_hash: 32 raw bytes, or 64-char hex.
    publisher: 28-byte VKH, or 56-char hex.
    """
    if price < 0:
        raise ValueError("price must be >= 0 lovelace")

    h = _as_bytes(content_hash, hex_ok=True)
    if len(h) != 32:
        raise ValueError(f"content_hash must be 32 bytes, got {len(h)}")

    pub = _as_bytes(publisher, hex_ok=True)
    if len(pub) != 28:
        raise ValueError(f"publisher VKH must be 28 bytes, got {len(pub)}")

    return PackListing(
        pack_id=_as_bytes(pack_id),
        content_hash=h,
        price=int(price),
        publisher=pub,
        license_code=_as_bytes(license_code),
    )


def build_redeemer(action: str) -> PlutusData:
    a = (action or "").strip().lower()
    if a == "buy":
        return Buy()
    if a == "cancel":
        return Cancel()
    raise ValueError("action must be 'buy' or 'cancel'")


def listing_to_cbor_hex(listing: PackListing) -> str:
    """Debug / logs: CBOR hex of the datum."""
    return listing.to_cbor_hex()


def redeemer_to_cbor_hex(redeemer: PlutusData) -> str:
    return redeemer.to_cbor_hex()


# --- content hash (demo canonicalisation) -------------------------------------

def sha256_file(path: Path) -> bytes:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.digest()


def content_hash_from_manifest(manifest_path: Path) -> bytes:
    """
    Demo hash: SHA-256 of canonical JSON (sorted keys, no extra whitespace).
    Replace with your export_dkp canonical body when wiring ai-dev.
    """
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).digest()


def content_hash_hex(digest: bytes) -> str:
    return digest.hex()
