from pathlib import Path
import json,re
import pytest
from scripts.lab.review_pack.workbook_render import read_workbook_payload, workbook_source_path
from scripts.lab.review_pack.html2md import Parser
from scripts.lab.review_pack.explanation_content import text
ROOT=Path(__file__).resolve().parents[1]

def audit_experiment(number):
    folder=ROOT/'복습노트'/f'실험{number:02d}'
    m=json.loads((folder/'.pack/manifest.json').read_text())
    selected=[p for p in m['problems'] if p['status']=='included']
    q=read_workbook_payload(workbook_source_path(folder,m,'question'))['problems']
    tree=Parser();tree.feed((folder/f'실험{number:02d}_문제설명.html').read_text())
    articles=[n for n in tree.root.walk() if n.tag=='article' and 'topic' in n.attrs.get('class','').split()]
    report=(folder/'.pack/problem-explanations/검증결과.md').read_text()
    return dict(counts=(len(selected),len(q),len(articles)),
        ids=([p['id'] for p in selected],[p['id'] for p in q],[n.attrs['id'] for n in articles]),
        numbers=([str(i) for i in range(1,len(selected)+1)],[p['number'] for p in q],[re.search(r'문제 (\d+)',text(n)).group(1) for n in articles]),
        subparts_complete=all('| '+p['id']+' |' in report for p in selected),answer_status={p['id']:p['answer_status'] for p in selected},articles=articles,version=m['problem_explanation_version'])

@pytest.mark.parametrize('number,expected',[(1,12),(2,14),(3,15),(4,12),(5,19),(6,20)])
def test_experiment_coverage(number,expected):
    result=audit_experiment(number)
    assert result['counts']==(expected,expected,expected)
    assert result['ids'][0]==result['ids'][1]==result['ids'][2]
    assert result['numbers'][0]==result['numbers'][1]==result['numbers'][2]
    assert result['subparts_complete']
    expected_keys = ('solve',) if result['version'] == 3 else ('understand','recall','start','solve','verify','pitfall','retry')
    for article in result['articles']:
        for key in expected_keys:
            assert sum(n.attrs.get('data-explanation')==key for n in article.walk())==1
        if result['version'] == 3:
            assert sum(n.attrs.get('data-explanation-answer')=='true' for n in article.walk())==1

@pytest.mark.parametrize('number,states',[(1,{'q-deq':'disputed'}),(2,{'q-region':'disputed','q-delay-transition':'unresolved','q-transition':'unresolved','q-speed':'unresolved'}),(3,{'q-fa-design':'disputed','q-fs-roles':'disputed','q-cs-roles-sub':'unresolved'}),(4,{'q-tri':'disputed','q-demux4':'disputed'})])
def test_experiment_answer_states(number,states):
    result=audit_experiment(number)
    for ident,state in states.items():
        assert result['answer_status'][ident]==state
        assert ('답안 충돌' if state=='disputed' else '정답 미확정') in text(next(n for n in result['articles'] if n.attrs['id']==ident))

@pytest.mark.parametrize('number,expected', [(1,12),(2,14),(3,15),(4,12),(5,19),(6,20)])
def test_recall_published(number, expected):
    from scripts.lab.review_pack.explanation_content import _body_text, _has_visible_content
    folder = ROOT/'복습노트'/f'실험{number:02d}'
    m = json.loads((folder/'.pack/manifest.json').read_text(encoding='utf-8'))
    assert m['problem_explanation_version'] in (2, 3)
    result = audit_experiment(number)
    assert result['counts'] == (expected,expected,expected)
    assert result['ids'][0] == result['ids'][1] == result['ids'][2]
    for article in result['articles']:
        sections = [n.attrs['data-explanation'] for n in article.children
                    if hasattr(n,'attrs') and 'data-explanation' in n.attrs]
        if m['problem_explanation_version'] == 3:
            assert sections == ['solve']
            answer = [n for n in article.walk() if n.attrs.get('data-explanation-answer') == 'true']
            assert len(answer) == 1 and _has_visible_content(answer[0])
        else:
            assert sections == ['understand','recall','start','solve','verify','pitfall','retry']
            recall = next(n for n in article.walk() if n.attrs.get('data-explanation') == 'recall')
            assert _body_text(recall).strip()
            summary = [n for n in article.walk() if n.attrs.get('data-summary') == 'recall']
            assert len(summary) == 1 and _body_text(summary[0]).strip()
    assert result['subparts_complete']

@pytest.mark.parametrize('number',range(1,7))
def test_published_recall(number):
    folder=ROOT/'복습노트'/f'실험{number:02d}'
    m = json.loads((folder/'.pack/manifest.json').read_text(encoding='utf-8'))
    tree=Parser();tree.feed((folder/f'실험{number:02d}_문제설명.html').read_text())
    articles=[n for n in tree.root.walk() if n.tag=='article' and 'topic' in n.attrs.get('class','').split()]
    assert articles
    for article in articles:
        regions=[n.attrs['data-explanation'] for n in article.walk() if n.attrs.get('data-explanation')]
        if m['problem_explanation_version'] == 3:
            assert regions == ['solve']
            assert sum(n.attrs.get('data-explanation-answer') == 'true' for n in article.walk()) == 1
        else:
            assert regions[:2]==['understand','recall']
            assert any(n.tag=='p' and 'cue' in n.attrs.get('class','').split() for n in article.walk())
