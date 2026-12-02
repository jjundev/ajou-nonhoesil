"""Paths shared by the concept-check commands."""
import sys
from hashlib import sha256
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
REPO = SKILL.parents[2]
ASSETS = SKILL / "assets"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

ASSET_HASHES = {
    "review-template.html": "b8df4750f44ce1e6e4487133049e480cf1be2236d92bd6d8af8a56df2d400927",
    "review-interaction.css": "5700e02b9a686b4c2af0b00a3deee81a8531a52c5c1bd2ec5f1e6bb1e44ab37f",
    "review-interaction.js": "24fc87c36811fec8be82311d6ac917154479d3184d0fa149c1e8ea9d602de748",
    "review-prompt.js": "344d3a7bc4ffad6eb84c9e2fa6951185de42a6feb28d2ce5a9793d203606ef45",
}


def read_asset(name):
    data = (ASSETS / name).read_bytes()
    if sha256(data).hexdigest() != ASSET_HASHES[name]:
        raise ValueError(f"자구알 원본과 해시가 달라요: {name}")
    return data.decode("utf-8")
