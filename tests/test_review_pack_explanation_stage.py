from pathlib import Path
import hashlib,json
import pytest
from tests.test_review_pack_explanation_content import setup,FRAGMENT
from scripts.lab.review_pack.render import assemble
from scripts.lab.review_pack.html2md import convert_pack
from scripts.lab.review_pack.explanation_stage import prepare_explanation_stage
from scripts.lab.review_pack.explanation_checks import check_explanations
ASSETS=Path('.claude/skills/logic-lab-review-pack/assets')

def pack(tmp_path, experiment=4):
    m,run,data=setup(tmp_path)
    m['experiment'] = experiment
    del m['problem_explanation_version'];del m['explanation_checks']
    folder=tmp_path/'pack';paths=assemble(m,run,folder,ASSETS)
    convert_pack(paths['note_html'],paths['review_html'],manifest=m)
    (folder/f'실험{experiment:02d}_기출문제.pdf').write_bytes(b'pdf-preserve')
    m['generated_files']=sorted(p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file())
    (folder/'.pack/manifest.json').write_text(json.dumps(m,ensure_ascii=False))
    (folder/'사용자메모.md').write_text('사용자 기록')
    return folder,run/'problem-explanations'

def hashes(folder):return {p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file()}

def test_stage_preserves_existing_bytes(tmp_path):
    folder,author=pack(tmp_path);before=hashes(folder)
    stage=prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    after=hashes(stage)
    assert hashes(folder)==before
    assert '사용자메모.md' not in after
    for name,value in before.items():
        if name not in {'.pack/manifest.json','사용자메모.md'}:assert after[name]==value
    m=json.loads((stage/'.pack/manifest.json').read_text())
    assert check_explanations(stage,m)==[]
    assert set(m['generated_files'])==set(after)
    assert m['explanation_checks']['browser']=='not_run'

def test_failed_stage_never_mutates_source(tmp_path):
    folder,author=pack(tmp_path);before=hashes(folder)
    (author/'q-mux-001.html').unlink()
    with pytest.raises(ValueError):prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    assert hashes(folder)==before

def test_explanation_only_rerun_is_deterministic(tmp_path):
    folder,author=pack(tmp_path)
    a=prepare_explanation_stage(folder,author,tmp_path/'a', explanation_version=1);b=prepare_explanation_stage(folder,author,tmp_path/'b', explanation_version=1)
    assert hashes(a)==hashes(b)
    with pytest.raises(ValueError):prepare_explanation_stage(folder,author,a, explanation_version=1)

@pytest.mark.parametrize('mutation',['delete','body','link'])
def test_check_detects_missing_or_modified_explanation(tmp_path,mutation):
    folder,author=pack(tmp_path);stage=prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    path=stage/'실험04_문제설명.html';m=json.loads((stage/'.pack/manifest.json').read_text())
    if mutation=='delete':path.unlink()
    else:path.write_text(path.read_text().replace('Y=I0예요.','removed' if mutation=='body' else '<a href="missing.html#x">Y</a>'))
    assert check_explanations(stage,m)

def test_unreviewed_explanation_cannot_publish(tmp_path):
    from scripts.lab.review_pack.publish import publish
    folder,author=pack(tmp_path);stage=prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    with pytest.raises(ValueError,match='문제설명 검토'):publish(stage,tmp_path/'복습노트/실험04',tmp_path)

def test_original_publish_guards_remain(tmp_path):
    folder,author=pack(tmp_path);before=hashes(folder)
    (folder/'.pack/assets/widgets.js').unlink()
    with pytest.raises(ValueError):prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    assert hashes(folder)=={k:v for k,v in before.items() if k!='.pack/assets/widgets.js'}

def test_duplicate_html_id_cannot_break_question_navigation(tmp_path):
    folder,author=pack(tmp_path)
    path=author/'q-mux-001.html'
    path.write_text(path.read_text().replace('선택선이 고른 입력을 찾아요.','<span id="q-mux-001">선택선이 고른 입력을 찾아요.</span>'))
    with pytest.raises(ValueError,match='duplicate ID'):
        prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)

def test_workbook_question_and_review_anchors_are_valid(tmp_path):
    folder,author=pack(tmp_path)
    path=author/'q-mux-001.html'
    path.write_text(path.read_text().replace('Y=I0예요.','Y=I0예요. <a href="{{REVIEW_HREF}}#q-mux-001">기출풀이의 같은 문항</a>'))
    stage=prepare_explanation_stage(folder,author,tmp_path/'stage', explanation_version=1)
    m=json.loads((stage/'.pack/manifest.json').read_text())
    assert check_explanations(stage,m)==[]


def test_v2_stage_preserves_others_and_resets_review(tmp_path):
    import json
    from tests._explanation_recall_fixture import FRAGMENT_V2
    folder, author = pack(tmp_path)
    before = hashes(folder)
    (author/'q-mux-001.html').write_text(FRAGMENT_V2, encoding='utf-8')
    first = prepare_explanation_stage(folder, author, tmp_path/'first', explanation_version=2)
    m = json.loads((first/'.pack/manifest.json').read_text(encoding='utf-8'))
    assert m['problem_explanation_version'] == 2
    assert set(m['explanation_checks'].values()) == {'not_run'}
    assert hashes(folder) == before
    for name, value in before.items():
        if name not in {'.pack/manifest.json','사용자메모.md'}:
            assert hashes(first)[name] == value
    m['explanation_checks'] = dict.fromkeys(m['explanation_checks'], 'pass')
    (first/'.pack/manifest.json').write_text(json.dumps(m), encoding='utf-8')
    changed = FRAGMENT_V2.replace('선택선이라는 단서', '입력 선택이라는 단서')
    (author/'q-mux-001.html').write_text(changed, encoding='utf-8')
    second = prepare_explanation_stage(first, author, tmp_path/'second', explanation_version=2)
    newer = json.loads((second/'.pack/manifest.json').read_text(encoding='utf-8'))
    assert set(newer['explanation_checks'].values()) == {'not_run'}

def test_v2_invalid_author_does_not_write_stage_or_source(tmp_path):
    folder, author = pack(tmp_path)
    before = hashes(folder)
    with pytest.raises(ValueError):
        prepare_explanation_stage(folder, author, tmp_path/'bad', explanation_version=2)
    assert not (tmp_path/'bad').exists()
    assert hashes(folder) == before

def test_unreviewed_v2_cannot_publish(tmp_path):
    from tests._explanation_recall_fixture import FRAGMENT_V2
    from scripts.lab.review_pack.publish import publish
    folder, author = pack(tmp_path)
    (author/'q-mux-001.html').write_text(FRAGMENT_V2, encoding='utf-8')
    stage = prepare_explanation_stage(folder, author, tmp_path/'stage', explanation_version=2)
    with pytest.raises(ValueError, match='문제설명 검토'):
        publish(stage, tmp_path/'복습노트/실험04', tmp_path)


def test_explain_stage_cli_defaults_to_v3_and_allows_v1_v2(tmp_path):
    from scripts.lab.review_pack.__main__ import main
    from tests._explanation_recall_fixture import FRAGMENT_V2
    from tests.test_review_pack_explanation_content import FRAGMENT_V3
    folder, author = pack(tmp_path)
    (author/'q-mux-001.html').write_text(FRAGMENT_V3, encoding='utf-8')
    stage = tmp_path/'cli-v3'
    assert main(['explain-stage', '--folder', str(folder), '--author-root', str(author),
                 '--stage', str(stage)]) == 0
    assert json.loads((stage/'.pack/manifest.json').read_text(encoding='utf-8'))['problem_explanation_version'] == 3

    v2 = tmp_path/'v2'; v2.mkdir()
    folder, author = pack(v2)
    (author/'q-mux-001.html').write_text(FRAGMENT_V2, encoding='utf-8')
    stage = v2/'cli'
    assert main(['explain-stage', '--folder', str(folder), '--author-root', str(author),
                 '--stage', str(stage), '--explanation-version', '2']) == 0
    assert json.loads((stage/'.pack/manifest.json').read_text(encoding='utf-8'))['problem_explanation_version'] == 2

    v1 = tmp_path/'v1'; v1.mkdir()
    folder, author = pack(v1)
    stage = v1/'cli'
    assert main(['explain-stage', '--folder', str(folder), '--author-root', str(author),
                 '--stage', str(stage), '--explanation-version', '1']) == 0
    assert json.loads((stage/'.pack/manifest.json').read_text(encoding='utf-8'))['problem_explanation_version'] == 1


def test_v3_stage_auto_syncs_v3_css_without_leaking_to_note_layout(tmp_path):
    import re
    from tests.test_review_pack_explanation_content import FRAGMENT_V3
    from scripts.lab.review_pack.table_layout_upgrade import _layout_css
    folder, author = pack(tmp_path)
    (author/'q-mux-001.html').write_text(FRAGMENT_V3, encoding='utf-8')
    template = folder/'.pack/assets/note-template.html'
    stripped = re.sub(r'    /\* explanation-v3:start \*/.*?/\* explanation-v3:end \*/\n?', '',
                      template.read_text(encoding='utf-8'), flags=re.S)
    template.write_text(stripped, encoding='utf-8')
    stage = prepare_explanation_stage(folder, author, tmp_path/'stage-v3',
                                      sync_explanation_template=False, explanation_version=3)
    stage_template = (stage/'.pack/assets/note-template.html').read_text(encoding='utf-8')
    stage_html = (stage/'실험04_문제설명.html').read_text(encoding='utf-8')
    assert '/* explanation-v3:start */' in stage_template
    assert '/* explanation-v3:start */' in stage_html
    assert 'data-explanation-version="3"' in stage_html
    assert 'explanation-v3' not in '\n'.join(_layout_css())
    m = json.loads((stage/'.pack/manifest.json').read_text(encoding='utf-8'))
    assert check_explanations(stage, m) == []

def test_stage_copies_layout_and_syncs_explanation_css(tmp_path):
    folder,author=pack(tmp_path)
    (author/'table-layout.json').write_text(json.dumps(dict(version=1,tables=[])))
    template=folder/'.pack/assets/note-template.html'
    original=template.read_text();template.write_text(original.replace('/* explanation-table-layout:start */','/* explanation-table-layout:start */\n/* stale */'))
    stage=prepare_explanation_stage(folder,author,tmp_path/'stage',sync_explanation_template=True,explanation_version=1)
    m=json.loads((stage/'.pack/manifest.json').read_text())
    assert '.pack/problem-explanations/table-layout.json' in m['generated_files']
    assert '/* stale */' not in (stage/'.pack/assets/note-template.html').read_text()
    assert check_explanations(stage,m)==[]
    (stage/'.pack/problem-explanations/table-layout.json').write_text(json.dumps(dict(version=99,tables=[])))
    assert check_explanations(stage,m)
