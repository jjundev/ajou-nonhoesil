from pathlib import Path
from copy import deepcopy
import pytest
from tests._workbook_fixture import create_workbook_run
from scripts.lab.review_pack.manifest import output_names, validate_manifest
from scripts.lab.review_pack.explanation_content import load_explanations, recall_cue

FRAGMENT = '''<div class="layer eli5" data-explanation="recall"><span class="layer-title">이 문제를 보면 떠올려요</span><p class="lead cue">선택선 값 = 고를 입력 번호</p><p>문제에 선택선 S가 보이면 S의 값이 곧 출력으로 나갈 입력 번호라는 걸 떠올려요.</p></div>
<div class="layer eli5" data-explanation="understand"><span class="layer-title">무엇을 할까요</span><p>선택선이 고른 입력을 찾아요.</p></div>
<div class="layer formal" data-explanation="start"><span class="layer-title">첫 줄</span><p>S=0이면 I0를 골라요.</p></div>
<div class="layer formal" data-explanation="solve"><span class="layer-title">함께 풀어요</span><p>Y=I0예요.</p></div>
<div class="layer formal" data-explanation="verify"><span class="layer-title">답과 검산</span><p>선택선 0과 입력 번호 0이 같아요.</p></div>
<div class="layer warn" data-explanation="pitfall"><span class="layer-title">주의</span><p>선택선은 데이터가 아니에요.</p></div>
<div class="layer formal" data-explanation="retry"><span class="layer-title">다시 풀어요</span><ol><li>선택 입력을 찾아요.</li></ol></div>
<div class="sum" hidden><p><strong>떠올릴 것:</strong> 선택선 값 = 고를 입력 번호</p><p>S를 읽고 입력을 골라요.</p></div>'''

def setup(tmp_path):
    m, root = create_workbook_run(tmp_path)
    m['problem_explanation_version'] = 1
    m['explanation_checks'] = dict.fromkeys(('source_visual','content','independent','browser'), 'not_run')
    p = m['problems'][0]
    p['explanation_fragment'] = f'problem-explanations/{p["id"]}.html'
    (root/'problem-explanations').mkdir()
    (root/p['explanation_fragment']).write_text(FRAGMENT)
    payload = dict(meta=dict(mode='problems',total=1),problems=[dict(id=p['id'],number='1',title=p['title'],html=dict(original='<p>問題</p>',conditions='',ask='<p>Y?</p>'),figures=[])])
    return m,root,payload

def test_optional_explanation_contract(tmp_path):
    m,root,data=setup(tmp_path)
    assert validate_manifest(m)==[]
    names=output_names(4,review_presentation_version=2,problem_explanation_version=1)
    assert names['explanation_html']=='실험04_문제설명.html'
    assert names['explanation_md']=='실험04_문제설명.md'
    del m['problem_explanation_version'];del m['explanation_checks']
    assert validate_manifest(m)==[]
    assert 'explanation_html' not in output_names(4)

def test_included_only_and_payload_order(tmp_path):
    m,root,data=setup(tmp_path)
    m['problems'].append(dict(m['problems'][0],id='q-held',status='held',reason='읽기 어려움'))
    rows=load_explanations(m,data,root)
    assert [(r.problem['id'],r.problem['number']) for r in rows]==[(data['problems'][0]['id'],'1')]

@pytest.mark.parametrize('change',['missing','duplicate','number','foreign','title'])
def test_missing_duplicate_or_reordered_question_rejected(tmp_path,change):
    m,root,data=setup(tmp_path)
    if change=='missing':(root/m['problems'][0]['explanation_fragment']).unlink()
    if change=='duplicate':data['problems']*=2
    if change=='number':data['problems'][0]['number']='2'
    if change=='foreign':data['problems'][0]['id']='q-other'
    if change=='title':data['problems'][0]['title']='changed'
    with pytest.raises(ValueError):load_explanations(m,data,root)

@pytest.mark.parametrize('value',['../outside.html','/outside.html','<script>x</script>','<img onerror="x">','<a href="javascript:alert(1)">x</a>','<article id="x">x</article>'])
def test_unsafe_fragment_rejected(tmp_path,value):
    m,root,data=setup(tmp_path)
    if value.startswith(('/','..')):m['problems'][0]['explanation_fragment']=value
    else:(root/m['problems'][0]['explanation_fragment']).write_text(FRAGMENT+value)
    with pytest.raises(ValueError):load_explanations(m,data,root)

def test_symlink_rejected(tmp_path):
    m,root,data=setup(tmp_path);path=root/m['problems'][0]['explanation_fragment']
    original=path.read_text();path.unlink();other=tmp_path/'outside.html';other.write_text(original);path.symlink_to(other)
    with pytest.raises(ValueError):load_explanations(m,data,root)

@pytest.mark.parametrize('key',['recall','understand','start','solve','verify','pitfall','retry','sum'])
def test_required_learning_sections(tmp_path,key):
    m,root,data=setup(tmp_path)
    (root/m['problems'][0]['explanation_fragment']).write_text(FRAGMENT.replace(key,'removed'))
    with pytest.raises(ValueError):load_explanations(m,data,root)

CUE='<p class="lead cue">선택선 값 = 고를 입력 번호</p>'

def write(root,m,body):(root/m['problems'][0]['explanation_fragment']).write_text(body)

def test_recall_must_be_first(tmp_path):
    m,root,data=setup(tmp_path)
    recall,rest=FRAGMENT.split('\n',1)
    write(root,m,rest.replace('<div class="sum"',recall+'\n<div class="sum"'))
    with pytest.raises(ValueError,match='recall must be first'):load_explanations(m,data,root)

@pytest.mark.parametrize('cue',['','x'*61,'$$A$$','<strong>A</strong>'])
def test_bad_cue_rejected(tmp_path,cue):
    m,root,data=setup(tmp_path)
    write(root,m,FRAGMENT.replace('선택선 값 = 고를 입력 번호',cue))
    with pytest.raises(ValueError,match='cue must be 1-60 plain characters'):load_explanations(m,data,root)

def test_two_cues_rejected(tmp_path):
    m,root,data=setup(tmp_path);write(root,m,FRAGMENT.replace(CUE,CUE+CUE,1))
    with pytest.raises(ValueError,match='one cue'):load_explanations(m,data,root)

def test_recall_needs_reason(tmp_path):
    m,root,data=setup(tmp_path)
    write(root,m,FRAGMENT.replace('<p>문제에 선택선 S가 보이면 S의 값이 곧 출력으로 나갈 입력 번호라는 걸 떠올려요.</p>',''))
    with pytest.raises(ValueError,match='reason paragraph'):load_explanations(m,data,root)

def test_summary_must_lead_with_cue(tmp_path):
    m,root,data=setup(tmp_path);write(root,m,FRAGMENT.replace('<p><strong>떠올릴 것:</strong> 선택선 값 = 고를 입력 번호</p>',''))
    with pytest.raises(ValueError,match='떠올릴 것'):load_explanations(m,data,root)

def test_recall_cue_length_counts_decoded_text(tmp_path):
    m,root,data=setup(tmp_path);cue='Q&prime;'+'x'*58
    write(root,m,FRAGMENT.replace('선택선 값 = 고를 입력 번호',cue))
    load_explanations(m,data,root)
    assert recall_cue(FRAGMENT)=='선택선 값 = 고를 입력 번호'

def test_cue_outside_recall_rejected(tmp_path):
    m,root,data=setup(tmp_path)
    moved=FRAGMENT.replace(CUE,'<p>단서</p>',1).replace('<p>선택선이 고른 입력을 찾아요.</p>','<p>선택선이 고른 입력을 찾아요.</p>'+CUE)
    write(root,m,moved)
    with pytest.raises(ValueError,match='one cue'):load_explanations(m,data,root)

def test_summary_cue_must_match(tmp_path):
    m,root,data=setup(tmp_path)
    write(root,m,FRAGMENT.replace('<strong>떠올릴 것:</strong> 선택선 값 = 고를 입력 번호','<strong>떠올릴 것:</strong> 다른 구절'))
    with pytest.raises(ValueError,match='떠올릴 것'):load_explanations(m,data,root)


FRAGMENT_V3 = '''<div class="layer formal" data-explanation="solve">
<p>선택선 $S=0$이면 첫 번째 입력 $I_0$이 출력으로 연결돼요.</p>
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p><strong>$Y = I_0$</strong></p></div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#t-mux">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">선택선 값 $S$가 곧 출력 입력 번호예요.</p><p>정답: $Y=I_0$</p></div>'''


def setup_v3(tmp_path, fragment=FRAGMENT_V3):
    m, root, data = setup(tmp_path)
    m['problem_explanation_version'] = 3
    (root / m['problems'][0]['explanation_fragment']).write_text(fragment, encoding='utf-8')
    return m, root, data


def test_v3_valid_fragment_and_manifest(tmp_path):
    m, root, data = setup_v3(tmp_path)
    assert validate_manifest(m) == []
    names = output_names(4, review_presentation_version=2, problem_explanation_version=3)
    assert names['explanation_html'] == '실험04_문제설명.html'
    assert names['explanation_md'] == '실험04_문제설명.md'
    rows = load_explanations(m, data, root)
    assert len(rows) == 1


@pytest.mark.parametrize('fragment', [
    '''<div class="layer formal" data-explanation="solve">
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p><strong>$Y = I_0$</strong></p></div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#t-mux">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">요약</p></div>''',
    '''<div class="layer formal" data-explanation="solve">
<h4>풀이</h4>
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p><strong>$Y = I_0$</strong></p></div>
</div>
<div class="sum" hidden><p class="sum-lead">요약</p></div>''',
    '''<div class="layer formal" data-explanation="solve">
<p>선택선 $S=0$이면 첫 번째 입력 $I_0$이 출력으로 연결돼요.</p>
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4></div>
</div>
<div class="sum" hidden><p class="sum-lead">요약</p></div>''',
    '''<div class="layer formal" data-explanation="solve">
<p>선택선 $S=0$이면 첫 번째 입력 $I_0$이 출력으로 연결돼요.</p>
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p>&nbsp; </p></div>
</div>
<div class="sum" hidden><p class="sum-lead">요약</p></div>''',
])
def test_v3_empty_body_or_empty_answer_rejected(tmp_path, fragment):
    m, root, data = setup_v3(tmp_path, fragment)
    with pytest.raises(ValueError):
        load_explanations(m, data, root)


@pytest.mark.parametrize('fragment', [
    FRAGMENT_V3.replace('<div class="sum"', '<div class="layer formal" data-explanation="recall"><p>추가</p></div>\n<div class="sum"'),
    FRAGMENT_V3.replace('<p>선택선', '<div data-explanation="verify"><p>중첩</p></div><p>선택선'),
    FRAGMENT_V3.replace('<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p><strong>$Y = I_0$</strong></p></div>', ''),
    FRAGMENT_V3.replace('</div>\n<p class="concept-ref">', '</div><div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p>중복</p></div>\n<p class="concept-ref">'),
    '<div class="sum" hidden><p class="sum-lead">앞에 있음</p></div>\n' + FRAGMENT_V3.split('\n<div class="sum"')[0],
])
def test_v3_extra_or_nested_section_and_missing_answer_rejected(tmp_path, fragment):
    m, root, data = setup_v3(tmp_path, fragment)
    with pytest.raises(ValueError):
        load_explanations(m, data, root)


@pytest.mark.parametrize('state,label', [('disputed', '답안 충돌'), ('unresolved', '정답 미확정')])
def test_v3_non_verified_requires_warn_block(tmp_path, state, label):
    m, root, data = setup_v3(tmp_path)
    m['problems'][0]['answer_status'] = state
    # Plain <p> containing label without .note-warn/.warn must be rejected
    plain = FRAGMENT_V3.replace('<div class="answer-card"', f'<p>{label}: 확인 필요</p>\n<div class="answer-card"')
    write(root, m, plain)
    with pytest.raises(ValueError, match='uncertainty warning'):
        load_explanations(m, data, root)
    # Wrapped in .note-warn passes
    with_note_warn = FRAGMENT_V3.replace('<div class="answer-card"', f'<div class="note-warn"><p>{label}: 출처별 표기가 달라요.</p></div>\n<div class="answer-card"')
    write(root, m, with_note_warn)
    assert len(load_explanations(m, data, root)) == 1
    # Wrapped in .warn passes
    with_warn = FRAGMENT_V3.replace('<div class="answer-card"', f'<div class="warn"><p>{label}: 출처별 표기가 달라요.</p></div>\n<div class="answer-card"')
    write(root, m, with_warn)
    assert len(load_explanations(m, data, root)) == 1


def test_v3_answer_card_with_table_and_equation(tmp_path):
    from scripts.lab.review_pack.explanation_content import validate_fragment
    from scripts.lab.review_pack.equation_cards import separate_equations
    from scripts.lab.review_pack.table_cards import separate_tables
    from scripts.lab.review_pack.html2md import Parser

    fragment = '''<div class="layer formal" data-explanation="solve">
<p>선택선 $S$가 0이면 $I_0$, 1이면 $I_1$을 출력해요.</p>
<div class="answer-card" data-explanation-answer="true">
<h4>정답</h4>
<p>$$Y = \\overline{S}I_0 + SI_1$$</p>
<table><tr><th>$S$</th><th>$Y$</th></tr><tr><td>0</td><td>$I_0$</td></tr><tr><td>1</td><td>$I_1$</td></tr></table>
</div>
</div>
<div class="sum" hidden><p class="sum-lead">$S$에 따라 $I_0$ 또는 $I_1$을 선택해요.</p></div>'''
    validate_fragment(fragment, 'q-mux-001', 'verified', version=3)
    wrapped = separate_tables(separate_equations(fragment))
    parser = Parser()
    parser.feed(wrapped)
    answer = next(n for n in parser.root.walk() if n.attrs.get('data-explanation-answer') == 'true')
    classes = [n.attrs.get('class', '').split() for n in answer.walk()]
    assert any('equation-card' in c for c in classes)
    assert any('table-card' in c for c in classes)
