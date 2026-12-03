"""봉인 대장: 동결한 팩은 파일별 해시로만 검사하고, 갱신 도구는 손대지 못한다."""
import hashlib
import shutil
import unicodedata
from pathlib import Path

import pytest

from scripts.lab.review_pack.checks import check_pack
from scripts.lab.review_pack.seal import (
    check_seal, file_digest, live_packs, require_unsealed, seal, sealed_entry, unseal,
)

NOTES = Path('복습노트')


@pytest.fixture
def pack(tmp_path):
    # 실험06 은 일반 검사가 통과하는 팩이다. 갱신 도구의 --all 이 ROOT/복습노트 를 보므로 그 구조로 둔다.
    notes = tmp_path / '복습노트'
    notes.mkdir()
    (notes / '.vendor').symlink_to((NOTES / '.vendor').resolve(), target_is_directory=True)
    folder = notes / '실험06'
    shutil.copytree(NOTES / '실험06', folder)
    return folder


def test_seal_then_check_is_clean(pack):
    seal(pack, '시험')
    assert sealed_entry(pack)['reason'] == '시험'
    assert check_pack(pack) == [] and check_seal(pack) == []


def test_changed_missing_and_extra_files_are_named(pack):
    seal(pack, '시험')
    note = pack / f'{pack.name}_실험설명.html'
    note.write_bytes(note.read_bytes() + b'x')
    (pack / '.pack/manifest.json').unlink()
    (pack / '.pack/new.txt').write_text('x', encoding='utf-8')
    assert check_seal(pack) == [
        'Sealed pack changed: ' + note.name,
        'Sealed pack extra: .pack/new.txt',
        'Sealed pack missing: .pack/manifest.json']


def test_crlf_and_lf_text_hash_the_same(tmp_path):
    (tmp_path / 'a.html').write_bytes(b'a\r\nb\r\n'); (tmp_path / 'b.html').write_bytes(b'a\nb\n')
    (tmp_path / 'a.png').write_bytes(b'a\r\nb'); (tmp_path / 'b.png').write_bytes(b'a\nb')
    assert file_digest(tmp_path / 'a.html') == file_digest(tmp_path / 'b.html') == hashlib.sha256(b'a\nb\n').hexdigest()
    assert file_digest(tmp_path / 'a.png') != file_digest(tmp_path / 'b.png')


def test_failing_pack_is_not_sealed(pack):
    (pack / '메모.txt').write_text('x', encoding='utf-8')
    with pytest.raises(ValueError, match='Pack file outside'):
        seal(pack, '시험')
    assert sealed_entry(pack) is None


def test_seal_twice_is_refused(pack):
    seal(pack, '시험')
    with pytest.raises(ValueError, match='이미 봉인된 팩: 실험06'):
        seal(pack, '시험')


def test_unseal_returns_to_live_checks(pack):
    seal(pack, '시험'); unseal(pack)
    assert sealed_entry(pack) is None
    (pack / '메모.txt').write_text('x', encoding='utf-8')
    assert 'Pack file outside .pack/: 메모.txt' in check_pack(pack)
    with pytest.raises(ValueError):
        unseal(pack)


def test_live_packs_skips_sealed(pack):
    assert live_packs(pack.parent) == [pack]
    seal(pack, '시험')
    assert live_packs(pack.parent) == []
    with pytest.raises(ValueError, match=r'봉인된 팩: 실험06 \(unseal 후 다시 실행\)'):
        require_unsealed(pack)


def test_broken_ledger_stops_instead_of_unsealing(pack):
    (pack.parent / '.sealed.json').write_text('{깨짐', encoding='utf-8')
    with pytest.raises(ValueError, match=r'\.sealed\.json'):
        sealed_entry(pack)


def test_nfd_folder_name_matches_ledger_key(pack):
    seal(pack, '시험')
    assert sealed_entry(pack.parent / unicodedata.normalize('NFD', pack.name)) is not None


def test_copy_elsewhere_is_unsealed(pack, tmp_path):
    seal(pack, '시험')
    other = tmp_path / 'other'; other.mkdir()
    shutil.copytree(pack, other / pack.name)
    assert sealed_entry(other / pack.name) is None


def test_sealed_check_skips_regeneration(pack, monkeypatch):
    seal(pack, '시험')
    import scripts.lab.review_pack.explanation_checks as ec
    monkeypatch.setattr(ec, 'check_explanations', lambda *a: ['regenerated'])
    assert check_pack(pack) == []
    note = pack / f'{pack.name}_실험설명.html'
    note.write_bytes(note.read_bytes() + b'x')
    assert check_pack(pack) == ['Sealed pack changed: ' + note.name]


def test_cli_seal_unseal_and_refusals(pack, capsys):
    from scripts.lab.review_pack.__main__ import main
    assert main(['seal', '--folder', str(pack), '--reason', '시험']) == 0
    assert sealed_entry(pack)['reason'] == '시험'
    assert main(['rerender', '--folder', str(pack)]) == 1
    assert '봉인된 팩: 실험06 (unseal 후 다시 실행)' in capsys.readouterr().out
    assert main(['explain-stage', '--folder', str(pack), '--author-root', str(pack), '--stage', str(pack.parent / 'stage')]) == 1
    assert '봉인된 팩: 실험06' in capsys.readouterr().out
    assert main(['unseal', '--folder', str(pack)]) == 0
    assert sealed_entry(pack) is None
    assert main(['check', '--folder', str(pack)]) == 0


def test_publish_refuses_sealed_destination(pack, tmp_path):
    from scripts.lab.review_pack.publish import publish
    seal(pack, '시험')
    with pytest.raises(ValueError, match='봉인된 팩: 실험06'):
        publish(tmp_path / 'stage', pack, tmp_path)


@pytest.mark.parametrize('module', ['card_upgrade', 'navigation_upgrade', 'summary_upgrade', 'table_layout_upgrade'])
def test_upgrade_cli_refuses_sealed_folder_and_all_skips_it(pack, module, monkeypatch, capsys):
    import importlib
    mod = importlib.import_module('scripts.lab.review_pack.' + module)
    seal(pack, '시험')
    with pytest.raises(SystemExit) as stop:
        mod.main(['--folder', str(pack)])
    assert stop.value.code == 1
    assert '봉인된 팩: 실험06 (unseal 후 다시 실행)' in capsys.readouterr().err
    monkeypatch.setattr(mod, 'ROOT', pack.parent.parent)
    assert mod.main(['--all']) == 0
    assert '0 packs inspected' in capsys.readouterr().out

def test_labs_01_to_05_are_sealed_and_intact():
    for n in range(1, 6):
        folder = NOTES / f'실험{n:02d}'
        assert sealed_entry(folder) is not None, folder
        assert check_seal(folder) == [], folder
    assert [p.name for p in live_packs(NOTES)] == ['실험06', '실험07', '실험08', '실험09', '실험10']

# --- 최종 검토 반영: 봉인을 우회하는 경로 ---

def test_dot_and_relative_folder_paths_are_still_sealed(pack, monkeypatch):
    seal(pack, '시험')
    monkeypatch.chdir(pack)
    assert sealed_entry(Path('.')) is not None
    with pytest.raises(ValueError, match='봉인된 팩: 실험06'):
        require_unsealed(Path('.'))


@pytest.mark.parametrize('entry', ['null', '{}', '{"files": []}'])
def test_malformed_ledger_entry_stops_instead_of_unsealing(pack, entry):
    (pack.parent / '.sealed.json').write_text('{"실험06": ' + entry + '}', encoding='utf-8')
    with pytest.raises(ValueError, match=r'\.sealed\.json'):
        sealed_entry(pack)


def test_workbook_pdf_refuses_in_place_export_into_sealed_pack(pack, tmp_path, monkeypatch):
    from scripts.lab import workbook_pdf as wp
    monkeypatch.setattr(wp, '_render_pdf', lambda *a, **k: pytest.fail('봉인 팩에 PDF 를 다시 그리면 안 된다'))
    seal(pack, '시험')
    with pytest.raises(ValueError, match='봉인된 팩: 실험06'):
        wp.export(pack, '기출문제', pack)
    assert wp.main(['--folder', str(pack), '--kind', '기출문제']) == 1


def test_concept_check_publish_refuses_sealed_pack(pack, tmp_path):
    import subprocess, sys
    seal(pack, '시험')
    script = Path('.claude/skills/logic-lab-concept-check/scripts/delivery.py').resolve()
    result = subprocess.run([sys.executable, str(script), 'publish', '실험06',
                             '--root', str(pack.parent.parent), '--run', str(tmp_path / 'run')],
                            capture_output=True, text=True, encoding='utf-8')
    assert result.returncode == 1
    assert '봉인된 팩: 실험06' in result.stderr