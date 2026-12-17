"""Build 기말퀴즈 예상문제 v1 시험지 PDF (A4 landscape workbook) & 문제해설 HTML (v3)."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SRC_DIR = Path(__file__).resolve().parent
OUT_DIR = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from exam_data import EXAM_META, PROBLEMS
from figures import ALL_FIGURES
from verify_answers import verify_all

from scripts.lab.html2pdf import html_to_pdf
from scripts.lab.review_pack.equation_cards import separate_equations
from scripts.lab.review_pack.html2md import Parser
from scripts.lab.review_pack.manifest import replace_vendor_urls
from scripts.lab.review_pack.table_cards import separate_tables
from scripts.lab.review_pack.workbook_render import render_workbook_html
from scripts.lab.workbook_pdf import BUDGET_MS, check_pdf, check_pdf_content, dom_state

PDF_OUT = OUT_DIR / "기말퀴즈_예상문제_v1_시험지.pdf"
HTML_OUT = OUT_DIR / "기말퀴즈_예상문제_v1_문제해설.html"
WORKBOOK_ASSETS = ROOT / ".claude/skills/logic-lab-review-pack/assets"
NOTE_ASSETS = ROOT / "복습노트/실험10/.pack/assets"
VENDOR_SRC = ROOT / "복습노트/.vendor"
VENDOR_REL_FROM_V1 = "../../../복습노트/.vendor"


def build_workbook_payload(fig_dir: Path) -> dict:
    """Build workbook-problems JSON payload matching problem.html's exact contract."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    wb_problems = []
    for p in PROBLEMS:
        figs = []
        for f in p.get("figures", []):
            key = f["key"]
            svg_text = ALL_FIGURES[key]("print")
            svg_path = fig_dir / f"{key}.svg"
            svg_path.write_text(svg_text, encoding="utf-8")
            figs.append({
                "src": f"figures/{key}.svg",
                "w_mm": f["w_mm"],
                "h_mm": f["h_mm"],
            })
        wb_problems.append({
            "id": p["id"],
            "kind": p["kind"],
            "number": p["number"],
            "title": p["title"],
            "section": p["section"],
            "book_page": None,
            "difficulty": p["difficulty"],
            "sol": False,
            "original_lang": "ko",
            "depends_on": [],
            "html": {
                "original": p["html"]["original"],
                "conditions": p["html"]["conditions"],
                "ask": p["html"]["ask"],
            },
            "figures": figs,
            "hints": [],
        })
    return {
        "meta": {
            "mode": "problems",
            "title": EXAM_META["title"],
            "chapter": 0,
            "total": len(wb_problems),
        },
        "problems": wb_problems,
    }


def build_exam_pdf() -> Path:
    """Render A4 landscape workbook PDF via problem.html snapshot + full DOM/PDF checks."""
    with TemporaryDirectory(prefix="final-quiz-v1-") as tmp:
        scratch = Path(tmp)
        work = scratch / "exam"
        work.mkdir()
        # Link local .vendor at scratch/.vendor so ../.vendor resolves from work/exam.html
        os.symlink(VENDOR_SRC.resolve(), scratch / ".vendor")

        payload = build_workbook_payload(work / "figures")
        rendered_html = render_workbook_html(payload, WORKBOOK_ASSETS)

        # Keep a clean copy of the JSON payload in .src for traceability
        (SRC_DIR / "workbook-problems.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        exam_html = work / "exam.html"
        exam_html.write_text(rendered_html, encoding="utf-8")

        ready, overflow = dom_state(exam_html)
        if ready != "true" or overflow:
            raise RuntimeError(
                f"시험지 PDF 쪽 맞춤 실패: data-ready={ready!r}, data-overflow={overflow!r}"
            )

        tmp_pdf = scratch / PDF_OUT.name
        html_to_pdf(exam_html, tmp_pdf, virtual_time_budget=BUDGET_MS)

        problems = check_pdf(tmp_pdf, len(PROBLEMS), exact=True) + check_pdf_content(tmp_pdf)
        if problems:
            raise RuntimeError("시험지 PDF 검증 실패: " + "; ".join(problems))

        shutil.copy2(tmp_pdf, PDF_OUT)
    return PDF_OUT


def build_explanation_html() -> Path:
    """Assemble v3 문제해설 HTML using official note-template + dockable problem panel."""
    esc = lambda v: html.escape(str(v), quote=True)
    bodies: list[str] = []
    toc_items: list[str] = []

    for p in PROBLEMS:
        # 1. Problem reading panel (identical text/tables/figures to exam PDF)
        reading = f'<div class="layer formal" data-problem-reading="{esc(p["id"])}"><span class="layer-title">문제 읽기</span>'
        reading += f'<p><span class="badge">{esc(p["section"])}</span> <span class="badge">{esc(p["kind"])}</span></p>'
        for key, label in [("original", "문제"), ("conditions", "주어진 조건"), ("ask", "구할 것")]:
            val = p["html"].get(key, "").strip()
            if val:
                reading += f"<h4>{label}</h4>" + val
        for f in p.get("figures", []):
            svg_inline = ALL_FIGURES[f["key"]]("html")
            reading += (
                f'<figure class="figure">{svg_inline}'
                f'<figcaption>{esc(f["alt"])}</figcaption></figure>'
            )
        reading += "</div>"

        # 2. Solution fragment (v3 contract: solve + answer-card + hidden sum)
        frag = p["solve_html"]
        if "solution_figure" in p:
            sf = p["solution_figure"]
            sol_svg = ALL_FIGURES[sf["key"]]("html")
            sol_fig_html = (
                f'<figure class="figure">{sol_svg}'
                f'<figcaption>{esc(sf["caption"])}</figcaption></figure>'
            )
            frag = frag.replace("{{SOLUTION_FIGURE}}", sol_fig_html)

        article = (
            f'<article class="topic" id="{esc(p["id"])}">'
            f'<h3>문제 {esc(p["number"])} · {esc(p["title"])}</h3>'
            f'<div class="tags">'
            f'<span class="tag">{esc(p["part"])}</span>'
            f'<span class="tag">실험 {p["lab"]}</span>'
            f'<span class="tag">{p["points"]}점</span>'
            f'</div>'
            + separate_tables(separate_equations(reading))
            + separate_tables(separate_equations(frag))
            + "</article>"
        )
        bodies.append(article)
        toc_items.append(
            f'<li><a href="#{esc(p["id"])}"><span class="toc-title">'
            f'문제 {esc(p["number"])} · {esc(p["title"])} ({p["points"]}점)</span></a></li>'
        )

    toc_html = (
        '<nav class="toc" aria-label="이 페이지 목차">'
        f'<ol class="toc-list">{"".join(toc_items)}</ol>'
        '<div class="toc-links" style="margin-top:16px;padding-top:12px;border-top:1px solid var(--line);font-size:14px;display:flex;flex-direction:column;gap:8px;">'
        f'<a href="{esc(PDF_OUT.name)}">📄 시험지 PDF 열기 (12쪽)</a>'
        '<a href="../파이널정리노트/실험06_파이널정리노트.html">📘 실험 6 파이널정리노트</a>'
        '<a href="../파이널정리노트/실험07_파이널정리노트.html">📘 실험 7 파이널정리노트</a>'
        '<a href="../파이널정리노트/실험08_파이널정리노트.html">📘 실험 8 파이널정리노트</a>'
        '<a href="../파이널정리노트/실험09_파이널정리노트.html">📘 실험 9 파이널정리노트</a>'
        '<a href="../파이널정리노트/실험10_파이널정리노트.html">📘 실험 10 파이널정리노트</a>'
        "</div></nav>"
    )

    intro_table = (
        '<div class="table-card"><table>'
        "<thead><tr><th>파트</th><th>유형</th><th>문항</th><th>배점</th></tr></thead>"
        "<tbody>"
        "<tr><td>Part I</td><td>O / X 판별 + 오류 수정</td><td>1 ~ 3번 (실험 6·8·10)</td><td>12점</td></tr>"
        "<tr><td>Part II</td><td>빈칸 채우기 · 단답형</td><td>4 ~ 7번 (실험 6·7·8·9)</td><td>20점</td></tr>"
        "<tr><td>Part III</td><td>파형 · 추적표 · 회로 · 계산 · 서술</td><td>8 ~ 12번 (실험 6~10 각 1문항)</td><td>68점</td></tr>"
        "<tr><td><b>합계</b></td><td><b>브레드보드 제외 · 실시 범위 기준</b></td><td><b>총 12문항</b></td><td><b>100점</b></td></tr>"
        "</tbody></table></div>"
    )

    sections_html = (
        '<section id="learning">'
        f'<h2>문제를 함께 풀어요 · 시험지 1~12번과 1:1 대응</h2>'
        f'{"".join(bodies)}'
        "</section>"
    )

    template = (NOTE_ASSETS / "note-template.html").read_text(encoding="utf-8")
    panel_css = (NOTE_ASSETS / "explanation-panel.css").read_text(encoding="utf-8")
    panel_js = (NOTE_ASSETS / "explanation-panel.js").read_text(encoding="utf-8")

    # Apply v3 body attributes
    doc = template.replace(
        "<body",
        '<body data-problem-explanation="true" data-explanation-version="3"',
        1,
    )
    # Enhance hero with blueprint overview table right after hero subtitle
    doc, sub_cnt = re.subn(
        r"(<p>\{\{SUBTITLE\}\}</p>\s*)(</div>)",
        rf"\1{intro_table}\n    \2",
        doc,
        count=1,
    )
    assert sub_cnt == 1, "Hero subtitle anchor not found in note-template.html"

    values = {
        "PAGE_TITLE": f"{EXAM_META['title']} · 문제해설",
        "DESCRIPTION": EXAM_META["subtitle"],
        "BRAND": "기말퀴즈 v1 · 문제해설",
        "TITLE": f"{EXAM_META['title']} — 문제해설",
        "SUBTITLE": (
            f"{EXAM_META['subtitle']} · 시험지 PDF와 같은 번호로 읽으세요. "
            "우측 ‘요약’ 패널과 ‘문제’ 도킹 패널을 함께 열면 빠르게 채점·복습할 수 있습니다."
        ),
        "TOC": toc_html,
        "SECTIONS": sections_html,
        "FOOTER": (
            '<p>2026-2 논리회로실험(ECE253) 기말퀴즈 대비 · 실험 6~10 실시 범위 기준 · '
            f'<a href="{esc(PDF_OUT.name)}">시험지 PDF 열기</a></p>'
        ),
        "SCRIPTS": "",
        "RANGE": EXAM_META["range_key"],
    }
    for k, v in values.items():
        doc = doc.replace("{{" + k + "}}", v)

    # Inline explanation-panel CSS/JS and remap vendor paths for 퀴즈대비/기말퀴즈/v1/
    doc = doc.replace("</head>", f"  <style>\n{panel_css}\n  </style>\n</head>", 1)
    doc = doc.replace("</body>", f"  <script>\n{panel_js}\n  </script>\n</body>", 1)
    doc = replace_vendor_urls(doc)
    doc = doc.replace("../.vendor/", VENDOR_REL_FROM_V1 + "/")

    # Structural checks
    if "{{" in doc:
        leftover = re.findall(r"\{\{[^}]+\}\}", doc)
        raise RuntimeError(f"치환되지 않은 플레이스홀더 발견: {leftover}")

    parser = Parser()
    parser.feed(doc)
    ids = Counter(n.attrs["id"] for n in parser.root.walk() if n.attrs.get("id"))
    dups = [i for i, cnt in ids.items() if cnt > 1]
    if dups:
        raise RuntimeError(f"중복 ID 발견: {dups}")

    # Verify all relative local links exist on disk
    for m in re.finditer(r'(?:href|src)="([^"]+)"', doc):
        url = m.group(1)
        if url.startswith(("#", "http://", "https://", "data:")):
            continue
        rel = url.split("#", 1)[0]
        target = (OUT_DIR / rel).resolve()
        if not target.exists():
            raise RuntimeError(f"깨진 로컬 링크: {url} -> {target}")

    HTML_OUT.write_text(doc, encoding="utf-8")
    return HTML_OUT


def main() -> int:
    # 1. Structural invariants
    assert len(PROBLEMS) == 12, f"Expected 12 problems, got {len(PROBLEMS)}"
    total_pts = sum(p["points"] for p in PROBLEMS)
    assert total_pts == 100, f"Expected 100 points, got {total_pts}"

    # 2. Independent math/logic verification
    verify_all()
    print("[1/3] verify_answers.py 통과 (12문항 논리·수치·파형·핀맵 검산 완료)")

    # 3. Build Exam PDF
    pdf_path = build_exam_pdf()
    print(f"[2/3] 시험지 PDF 생성·검증 완료: {pdf_path} ({pdf_path.stat().st_size // 1024} KB, 12쪽)")

    # 4. Build Explanation HTML
    html_path = build_explanation_html()
    print(f"[3/3] 문제해설 HTML 생성·검증 완료: {html_path} ({html_path.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
