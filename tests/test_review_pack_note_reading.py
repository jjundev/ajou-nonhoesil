"""Note reading v1: conclusion first, compare rows marked, no generic titles or filler."""
import re
import shutil
from pathlib import Path
import pytest
from tests.test_review_pack_manifest import fixture
from scripts.lab.review_pack.render import assemble
from scripts.lab.review_pack.manifest import validate_manifest
from scripts.lab.review_pack.note_reading import reading_structure_errors
from scripts.lab.review_pack.html2md import export_document

RUN = Path('tests/fixtures/review_pack')
ASSETS = Path('.claude/skills/logic-lab-review-pack/assets')
SUM = '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>S=0</b> → I0</li></ul></div>'
GIST = '<p class="gist"><strong>S가 고른 입력이 출력돼요.</strong> S=0이면 I0이에요.</p>'


def layer(title, body, kind='eli5'):
    return f'<div class="layer {kind}"><span class="layer-title">{title}</span>{body}</div>'


def table(*marks):
    rows = ''.join(f'<tr data-row="{m}"><td>{i}</td></tr>' if m else f'<tr><td>{i}</td></tr>' for i, m in enumerate(marks))
    return f'<div class="table-wrap"><table><thead><tr><th>S</th></tr></thead><tbody>{rows}</tbody></table></div>'


GOOD = layer('S가 출력 입력을 골라요', GIST) + layer('S=0과 S=1을 비교해요', table('compare', None, 'compare', 'avoid'), 'formal') + SUM


def test_good_topic_passes():
    assert reading_structure_errors('t', GOOD) == []


@pytest.mark.parametrize('html,why', [
    (layer('S가 출력 입력을 골라요', '<p>S=0이면 I0이에요.</p>') + SUM, 'no gist'),
    (layer('S가 출력 입력을 골라요', '<p class="gist">S=0이면 I0이에요.</p>') + SUM, 'gist without strong'),
    (layer('S가 출력 입력을 골라요', '<p>앞 문단</p>' + GIST) + SUM, 'gist not first'),
    (layer('한눈에 보기', GIST) + SUM, 'generic title'),
    (layer('S가 출력 입력을 골라요', GIST) + layer('헷갈리기 쉬운 말', '<p>x</p>', 'warn') + SUM, 'generic warn title'),
    (layer('S가 출력 입력을 골라요', GIST + '<p>다섯 줄로 기억하면 충분해요.</p>') + SUM, 'filler'),
    (layer('S가 출력 입력을 골라요', GIST + '<p>아래 표는 외울 필요 없고 꺼내 쓰면 돼요.</p>') + SUM, 'filler'),
    (layer('S가 출력 입력을 골라요', GIST + table('compare', None)) + SUM, 'single compare row'),
    (layer('S가 출력 입력을 골라요', GIST + table('hl', 'hl')) + SUM, 'unknown mark'),
    ('<p>층 없음</p>' + SUM, 'no layer'),
])
def test_rejected(html, why):
    assert reading_structure_errors('t', html), why


def test_practice_title_is_allowed():
    assert reading_structure_errors('t', GOOD.replace(SUM, layer('한 단계만 풀어 봐요', '<p>?</p>', 'supp') + SUM)) == []


@pytest.mark.parametrize('extra,ok', [
    (dict(note_reading_version=1), True),
    (dict(note_reading_version=2), False),
    (dict(note_reading_version=True), False),
])
def test_manifest_version(extra, ok):
    m = fixture(); m.update(note_presentation_version=2, note_summary_version=2, **extra)
    assert (validate_manifest(m) == []) is ok


def test_manifest_needs_summary_v2():
    m = fixture(); m.update(note_presentation_version=2, note_reading_version=1)
    assert any('note_reading_version' in e for e in validate_manifest(m))


def _run(tmp_path, fragment):
    run = tmp_path / 'run'; shutil.copytree(RUN, run)
    (run / 'sections/t-mux.html').write_text(fragment, encoding='utf-8')
    m = fixture(); m.update(note_presentation_version=2, note_summary_version=2)
    return run, m


def test_build_enforces_only_when_opted_in(tmp_path):
    bad = layer('한눈에 보기', '<p>S=0이면 I0이에요.</p>') + SUM
    run, m = _run(tmp_path, bad)
    assemble(m, run, tmp_path / 'old', ASSETS)
    m['note_reading_version'] = 1
    with pytest.raises(ValueError, match='t-mux'):
        assemble(m, run, tmp_path / 'new', ASSETS)


def test_build_keeps_row_marks_and_md_bolds_compare_rows(tmp_path):
    run, m = _run(tmp_path, GOOD)
    m['note_reading_version'] = 1
    paths = assemble(m, run, tmp_path / 'stage', ASSETS)
    page = paths['note_html'].read_text(encoding='utf-8')
    page = page[page.index('<section id="learning">'):page.index('</main>')]
    assert page.count('data-row="compare"') == 2 and 'data-row="avoid"' in page
    assert '<p class="gist">' in page
    md, _ = export_document(paths['note_html'], export=False)
    assert '| **0** |' in md and '| **2** |' in md and '| 1 |' in md and '| 3 |' in md


def test_template_has_one_reading_block():
    text = (ASSETS / 'note-template.html').read_text(encoding='utf-8')
    assert text.count('/* note-reading:start */') == 1 and text.count('/* note-reading:end */') == 1
    block = re.search(r'/\* note-reading:start \*/(.*?)/\* note-reading:end \*/', text, re.S).group(1)
    for selector in ('.gist', 'tr[data-row="compare"]', 'tr[data-row="avoid"]'):
        assert selector in block


def test_rejects_summary_only_signal_and_term():
    bad_sig = layer('제어 핀', GIST) + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>LT=L</b> → 전체 ON</li></ul></div>'
    assert any('LT' in e for e in reading_structure_errors('t', bad_sig))

    bad_term = layer('Toggle 동작', GIST) + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>하강 엣지</b> → 반전</li></ul></div>'
    assert any('하강 엣지' in e for e in reading_structure_errors('t', bad_term))


def test_summary_body_signal_normalization_and_korean_particles():
    ok = (
        layer('비동기 제어', '<p class="gist"><strong>PR과 CLR은 1로 둬요.</strong> R0(1)과 R0(2)도 해제해요.</p>')
        + '<div class="sum" hidden><p class="sum-label">외울 규칙</p>'
        + '<ul class="sum-rules"><li><b>$\\mathrm{PR}=1$, $\\overline{\\mathrm{CLR}}=1$, $R_0(1)=\\mathrm{H}$</b> → 동작</li></ul></div>'
    )
    assert reading_structure_errors('t', ok) == []


def test_traps_contrast_terms_do_not_trigger_rule_error():
    ok = (
        layer('래치', '<p class="gist"><strong>Active Low로 동작해요.</strong> S=0이면 켜져요.</p>')
        + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>Active Low</b> → 0에서 동작</li></ul>'
        + '<p class="sum-label sum-label-warn">헷갈리지 마요</p><ul class="sum-traps"><li>Active High와 헷갈리지 마요.</li></ul></div>'
    )
    assert reading_structure_errors('t', ok) == []


def test_rejects_overbar_claim_without_markup_and_accepts_with_markup():
    bad = layer('제어 핀', '<p class="gist"><strong>LT는 이름 위에 줄이 있어서 L일 때 눌려요.</strong></p>') + SUM.replace('S=0', 'LT=L')
    assert any('overbar' in e for e in reading_structure_errors('t', bad))

    ok = layer('제어 핀', '<p class="gist"><strong>$\\overline{\\mathrm{LT}}$는 이름 위에 줄이 있어서 L일 때 눌려요.</strong></p>') + SUM.replace('S=0', '$\\overline{\\mathrm{LT}}=\\mathrm{L}$')
    assert reading_structure_errors('t', ok) == []


def test_almanac_details_satisfies_summary_body_check():
    html = (
        '<div class="layer eli5"><span class="layer-title">74HC03은 풀업 저항으로 1을 만들어요</span>'
        '<p class="gist"><strong>출력단에 10kΩ 풀업을 달아야 High가 나와요.</strong></p>'
        '<details class="almanac" id="alm-wired-and">'
        '<summary><span class="badge supp">심화 원리</span> 오픈 드레인과 wired-AND 추론</summary>'
        '<p>74HC03은 오픈 드레인 출력이라 묶으면 wired-AND로 동작해요.</p>'
        '</details></div>'
        '<div class="sum" hidden><p class="sum-label">외울 규칙</p>'
        '<ul class="sum-rules"><li><b>74HC03 오픈 드레인</b> → wired-AND 버스 구성 가능</li></ul></div>'
    )
    assert reading_structure_errors('t-opendrain', html) == []


def test_almanac_hash_navigation_opens_details(tmp_path):
    playwright = pytest.importorskip('playwright.sync_api')
    tpl = Path('.claude/skills/logic-lab-review-pack/assets/note-template.html').read_text(encoding='utf-8')
    toc = '<nav class="toc" aria-label="이 페이지 목차"><ol class="toc-list"><li><a href="#t-a"><span class="toc-title">A</span></a></li><li><a href="#t-b"><span class="toc-title">B</span></a></li></ol></nav>'
    sec = (
        '<section id="learning"><h2>실험 이해</h2>'
        '<article class="topic" id="t-a"><h3>토픽 A</h3><div class="layer eli5"><span class="layer-title">결론 A</span><p class="gist"><strong>핵심 A예요.</strong></p></div></article>'
        '<article class="topic" id="t-b"><h3>토픽 B</h3><div class="layer eli5"><span class="layer-title">결론 B</span><p class="gist"><strong>핵심 B예요.</strong></p>'
        '<details class="almanac" id="alm-deep"><summary><span class="badge supp">심화 원리</span> 접힌 설명</summary><p id="alm-inner">안쪽 본문</p></details>'
        '</div></article></section>'
    )
    for k, v in dict(PAGE_TITLE='T', DESCRIPTION='D', BRAND='실험 설명', TITLE='T', SUBTITLE='S', INTRO='I', TOC=toc, SHEET_TOC=toc, SECTIONS=sec, PARTS=sec, FOOTER='', SCRIPTS='', RANGE='r', NOTE_HREF='note.html').items():
        tpl = tpl.replace('{{' + k + '}}', v)
    page_file = tmp_path / 'note.html'
    page_file.write_text(tpl, encoding='utf-8')
    with playwright.sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception as exc:
            pytest.skip(f'Chromium unavailable: {exc}')
        page = browser.new_page(viewport={'width': 1280, 'height': 800})
        page.goto(page_file.as_uri() + '#alm-deep')
        assert page.locator('#t-b').evaluate('el => el.classList.contains("is-current")')
        assert page.locator('#alm-deep').evaluate('el => el.open === true')
        page.evaluate('() => { document.getElementById("alm-deep").open = false; location.hash = "#t-a"; }')
        page.evaluate('() => { location.hash = "#alm-inner"; }')
        assert page.locator('#alm-deep').evaluate('el => el.open === true')
        browser.close()
