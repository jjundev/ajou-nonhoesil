"""Freeze published packs with a per-file hash ledger kept beside them.

The ledger is `<notes root>/.sealed.json`, keyed by the NFC pack folder name. A copy of a pack
made elsewhere has no ledger beside it, so it is an ordinary live pack.
"""
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unicodedata

SEAL_FILE = '.sealed.json'
TEXT_SUFFIXES = {'.html', '.md', '.json', '.css', '.js', '.svg', '.txt'}
IGNORED = {'.DS_Store'}


def file_digest(path: Path) -> str:
    # 작업 폴더의 줄바꿈은 OS 마다 다르다. 텍스트는 LF 로 맞춰 해시한다.
    data = Path(path).read_bytes()
    if Path(path).suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def _key(folder: Path) -> str:
    # `--folder .` 이나 링크로 와도 같은 팩이다 — 실제 경로로 풀어서 이름을 읽는다.
    return unicodedata.normalize('NFC', Path(folder).resolve().name)


def _ledger_path(folder: Path) -> Path:
    return Path(folder).resolve().parent / SEAL_FILE


def _read_ledger(folder: Path) -> dict:
    path = _ledger_path(folder)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError(f'{path}: unreadable seal ledger ({exc})') from None
    if not isinstance(data, dict):
        raise ValueError(f'{path}: seal ledger must be an object')
    for name, entry in data.items():
        # 항목이 깨졌으면 봉인되지 않은 팩으로 넘기지 않고 멈춘다.
        if not isinstance(entry, dict) or not isinstance(entry.get('files'), dict):
            raise ValueError(f'{path}: malformed seal entry for {name}')
    return data


def _write_ledger(folder: Path, ledger: dict) -> None:
    path = _ledger_path(folder)
    data = (json.dumps(ledger, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')
    # 갱신 도구들이 이 모듈을 import 하므로 navigation_upgrade 의 쓰기 함수를 빌리지 않는다(순환 import).
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _hashes(folder: Path) -> dict:
    folder = Path(folder)
    return {
        unicodedata.normalize('NFC', p.relative_to(folder).as_posix()): file_digest(p)
        for p in sorted(folder.rglob('*'))
        if p.is_file() and p.name not in IGNORED
    }


def sealed_entry(folder: Path) -> dict | None:
    return _read_ledger(folder).get(_key(folder))


def check_seal(folder: Path) -> list[str]:
    entry = sealed_entry(folder)
    if entry is None:
        return []
    recorded, actual = entry['files'], _hashes(folder)
    changed = sorted(p for p in recorded if p in actual and actual[p] != recorded[p])
    extra = sorted(p for p in actual if p not in recorded)
    missing = sorted(p for p in recorded if p not in actual)
    return ([f'Sealed pack changed: {p}' for p in changed]
            + [f'Sealed pack extra: {p}' for p in extra]
            + [f'Sealed pack missing: {p}' for p in missing])


def seal(folder: Path, reason: str) -> None:
    from .checks import check_pack  # checks 가 이 모듈을 import 한다
    folder = Path(folder)
    ledger = _read_ledger(folder)
    if _key(folder) in ledger:
        raise ValueError(f'이미 봉인된 팩: {_key(folder)}')
    errors = check_pack(folder)
    if errors:
        raise ValueError('; '.join(errors))
    ledger[_key(folder)] = {'sealed_on': date.today().isoformat(), 'reason': reason, 'files': _hashes(folder)}
    _write_ledger(folder, ledger)


def unseal(folder: Path) -> None:
    ledger = _read_ledger(folder)
    if _key(folder) not in ledger:
        raise ValueError(f'봉인되지 않은 팩: {_key(folder)}')
    del ledger[_key(folder)]
    _write_ledger(folder, ledger)


def live_packs(notes_root: Path, pattern: str = '실험[0-9][0-9]') -> list[Path]:
    return [p for p in sorted(Path(notes_root).glob(pattern)) if p.is_dir() and sealed_entry(p) is None]


def require_unsealed(folder: Path) -> None:
    if sealed_entry(folder) is not None:
        raise ValueError(f'봉인된 팩: {_key(folder)} (unseal 후 다시 실행)')
