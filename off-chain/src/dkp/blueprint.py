"""Load Aiken blueprint (plutus.json) and resolve pack_listing script."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pycardano import PlutusV3Script, ScriptHash, script_hash


def load_blueprint(path: Path | None = None) -> dict[str, Any]:
    path = path or default_blueprint_path()
    return json.loads(path.read_text(encoding="utf-8"))


def find_validator(blueprint: dict[str, Any], title_substr: str = "pack_listing") -> dict[str, Any]:
    """
    Aiken blueprint 'validators' entries use titles like 'pack_listing.pack_listing.spend'.
    """
    validators = blueprint.get("validators") or []
    title_substr = title_substr.lower()
    matches = [
        v
        for v in validators
        if title_substr in str(v.get("title", "")).lower()
    ]
    if not matches:
        titles = [v.get("title") for v in validators]
        raise KeyError(f"No validator matching {title_substr!r}. Have: {titles}")
    # Prefer spend
    for v in matches:
        if str(v.get("title", "")).endswith(".spend") or "spend" in str(v.get("title", "")):
            return v
    return matches[0]


def pack_listing_script(blueprint_path: Path | None = None) -> PlutusV3Script:
    bp = load_blueprint(blueprint_path)
    v = find_validator(bp, "pack_listing")
    compiled = v.get("compiledCode") or v.get("compiled_code")
    if not compiled:
        raise KeyError(f"No compiledCode on validator {v.get('title')}")
    # compiledCode is hex-encoded CBOR of the script
    return PlutusV3Script(bytes.fromhex(compiled))


def pack_listing_script_hash(blueprint_path: Path | None = None) -> ScriptHash:
    return script_hash(pack_listing_script(blueprint_path))

REPO_ROOT_MARKERS = ("on-chain", "off-chain", "spec")

def find_repo_root(start: Path | None = None) -> Path:
    p = (start or Path.cwd()).resolve()
    for cand in [p, *p.parents]:
        if all((cand / m).exists() for m in ("on-chain", "off-chain")):
            return cand
    return p

def default_blueprint_path() -> Path:
    root = find_repo_root()
    candidates = [
        root / "on-chain" / "plutus.json",
        root / "on-chain" / "build" / "plutus.json",
        root / "plutus.json",
        Path.cwd() / "plutus.json",
    ]
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError(
        "plutus.json not found. From on-chain/: aiken build\n"
        f"Tried: {', '.join(str(c) for c in candidates)}"
    )