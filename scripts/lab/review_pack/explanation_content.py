"""Authored teaching fragments matched to the existing question projection.

Structural checks do not replace a review of the explanation's meaning.
"""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, unquote
from .html2md import Parser, Node
from .manifest import safe_relative

SECTIONS_BY_VERSION = {
    1: ('understand','start','solve','verify','pitfall','retry'),
    2: ('understand','recall','start','solve','verify','pitfall','retry'),
    3: ('solve',),
}
SECTIONS = SECTIONS_BY_VERSION[1]
RECALL_CUE_MAX = 60
CHECK_KEYS = ('source_visual','content','independent','browser')


def explanation_sections(version: int) -> tuple[str, ...]:
    if type(version) is not int or version not in SECTIONS_BY_VERSION:
        raise ValueError('Unsupported explanation version')
    return SECTIONS_BY_VERSION[version]

@dataclass(frozen=True)
class Explanation:
    problem: dict
    fragment: str

def within(root: Path, relative: str) -> Path:
    if not safe_relative(relative):
        raise ValueError('Unsafe explanation path: '+str(relative))
    root=Path(root).resolve(); path=root
    for part in Path(relative).parts:
        path=path/part
        if path.is_symlink(): raise ValueError('Symlink explanation path: '+relative)
    if not path.resolve().is_relative_to(root): raise ValueError('Explanation outside root')
    return path

def text(node):
    return ''.join(c if isinstance(c,str) else text(c) for c in node.children)


def cues(nodes):
    return [n for n in nodes if n.tag=='p' and 'cue' in n.attrs.get('class','').split()]

def recall_cue(fragment: str) -> str:
    parser=Parser();parser.feed(fragment)
    found=cues(parser.root.walk())
    if not found: raise ValueError('missing recall cue')
    return text(found[0]).strip()

def _body_text(node, *, target=None, ignore_hidden=None) -> str:
    if isinstance(node, str):
        return node if target is None else ''
    if (node.tag in {'h1','h2','h3','h4','h5','h6'}
            or 'layer-title' in node.attrs.get('class','').split()
            or ('hidden' in node.attrs and node is not ignore_hidden)
            or node.attrs.get('aria-hidden') == 'true'):
        return ''
    if node is target:
        target = None
    return ''.join(_body_text(child, target=target, ignore_hidden=ignore_hidden)
                   for child in node.children)


def _validate_v2(root, ident: str) -> None:
    all_sections = [n for n in root.walk() if 'data-explanation' in n.attrs]
    direct = [n for n in root.children if isinstance(n, Node) and 'data-explanation' in n.attrs]
    if len(all_sections) != len(direct):
        raise ValueError(ident+': nested explanation section')
    if tuple(n.attrs['data-explanation'] for n in direct) != SECTIONS_BY_VERSION[2]:
        raise ValueError(ident+': explanation section order/coverage')
    for n in direct:
        classes = n.attrs.get('class','').split()
        if 'layer' not in classes:
            raise ValueError(ident+': explanation requires layer')
        if n.attrs['data-explanation'] == 'recall':
            if 'formal' not in classes or not _body_text(n).strip():
                raise ValueError(ident+': recall needs visible concept explanation')
    sums = [n for n in root.children if isinstance(n, Node) and 'sum' in n.attrs.get('class','').split()]
    summary = [(s, n) for s in sums for n in s.walk()
               if n.attrs.get('data-summary') == 'recall']
    if len(summary) != 1 or not _body_text(
            summary[0][0], target=summary[0][1], ignore_hidden=summary[0][0]).strip():
        raise ValueError(ident+': summary needs recall body')


def _has_visible_content(node, *, exclude_ids=(), ignore_hidden=None) -> bool:
    if isinstance(node, str):
        return bool(node.replace('\xa0', ' ').strip())
    if id(node) in exclude_ids:
        return False
    if (node.tag in {'h1','h2','h3','h4','h5','h6'}
            or 'layer-title' in node.attrs.get('class','').split()
            or ('hidden' in node.attrs and node is not ignore_hidden)
            or node.attrs.get('aria-hidden') == 'true'):
        return False
    if node.tag in {'img','svg','table'}:
        return True
    return any(_has_visible_content(child, exclude_ids=exclude_ids, ignore_hidden=ignore_hidden)
               for child in node.children)


def _validate_v3(root, ident: str, state: str) -> None:
    all_sections = [n for n in root.walk() if 'data-explanation' in n.attrs]
    direct = [n for n in root.children if isinstance(n, Node) and 'data-explanation' in n.attrs]
    if len(all_sections) != len(direct):
        raise ValueError(ident+': nested explanation section')
    if tuple(n.attrs['data-explanation'] for n in direct) != SECTIONS_BY_VERSION[3]:
        raise ValueError(ident+': v3 explanation requires a single direct solve section')
    solve = direct[0]
    solve_classes = solve.attrs.get('class','').split()
    if solve.tag != 'div' or 'layer' not in solve_classes or 'formal' not in solve_classes:
        raise ValueError(ident+': v3 solve requires div.layer.formal')
    meaningful = [c for c in root.children if isinstance(c, Node) or (isinstance(c, str) and c.strip())]
    sums = [n for n in root.children if isinstance(n, Node) and 'sum' in n.attrs.get('class','').split()]
    if (len(sums) != 1 or sums[0].tag != 'div' or 'hidden' not in sums[0].attrs
            or len(meaningful) != 2 or meaningful[0] is not solve or meaningful[1] is not sums[0]):
        raise ValueError(ident+': v3 requires direct solve followed by direct div.sum[hidden]')
    if not _has_visible_content(sums[0], ignore_hidden=sums[0]):
        raise ValueError(ident+': missing summary body')
    all_answers = [n for n in root.walk() if 'data-explanation-answer' in n.attrs]
    answers = [n for n in solve.walk() if n.attrs.get('data-explanation-answer') == 'true']
    if len(all_answers) != 1 or len(answers) != 1:
        raise ValueError(ident+': v3 requires exactly one answer-card')
    answer = answers[0]
    if answer.tag != 'div' or 'answer-card' not in answer.attrs.get('class','').split():
        raise ValueError(ident+': answer-card must be div.answer-card')
    if not any(isinstance(c, Node) and c.tag == 'h4' and text(c).strip() for c in answer.children):
        raise ValueError(ident+': answer-card requires heading')
    if not _has_visible_content(answer):
        raise ValueError(ident+': answer-card requires visible answer body')
    exclude_ids = {id(answer), *(id(n) for n in solve.walk() if 'concept-ref' in n.attrs.get('class','').split())}
    if not _has_visible_content(solve, exclude_ids=exclude_ids):
        raise ValueError(ident+': solve requires visible explanation body')
    if state != 'verified':
        warns = ' '.join(
            text(n) for n in solve.walk()
            if {'warn', 'note-warn'} & set(n.attrs.get('class','').split())
        )
        expected = '답안 충돌' if state == 'disputed' else '정답 미확정'
        if expected not in warns:
            raise ValueError(ident+': missing uncertainty warning')


def validate_fragment(fragment: str, ident: str, state: str, *, version: int = 1) -> None:
    required = explanation_sections(version)
    parser=Parser();parser.feed(fragment);nodes=list(parser.root.walk())
    for n in nodes:
        if n.tag in {'script','style','iframe','object','embed','base','link','meta','article','h1','details','input','button','select'}:
            raise ValueError(ident+': forbidden explanation markup '+n.tag)
        for key,value in n.attrs.items():
            if key.lower().startswith('on') or key in {'style','srcset'}:
                raise ValueError(ident+': active explanation attribute '+key)
            if key in {'src','href','xlink:href'}:
                parts=urlsplit(unquote(value or ''))
                if parts.scheme or parts.netloc or (parts.path and not safe_relative(parts.path)):
                    raise ValueError(ident+': unsafe explanation resource '+str(value))
    if version == 3:
        _validate_v3(parser.root, ident, state)
        return
    has_recall = any(n.attrs.get('data-explanation')=='recall' for n in nodes)
    if version == 1 and (has_recall or cues(nodes)):
        required = ('recall',) + required
    for key in required:
        found=[n for n in nodes if n.attrs.get('data-explanation')==key]
        if len(found)!=1 or not text(found[0]).strip(): raise ValueError(ident+': missing/empty explanation '+key)
    if version == 2:
        _validate_v2(parser.root, ident)
    for cls in ('eli5','formal','warn'):
        if not any(cls in n.attrs.get('class','').split() for n in nodes): raise ValueError(ident+': missing layer '+cls)
    sums=[n for n in parser.root.children if isinstance(n,Node) and 'sum' in n.attrs.get('class','').split()]
    if len(sums)!=1 or 'hidden' not in sums[0].attrs or not text(sums[0]).strip(): raise ValueError(ident+': missing direct summary')
    if (version == 1 and has_recall) or cues(nodes):
        if version == 1 and next(n for n in nodes if n.attrs.get('data-explanation')).attrs['data-explanation']!='recall': raise ValueError(ident+': recall must be first')
        recall=next(n for n in nodes if n.attrs.get('data-explanation')=='recall')
        found=cues(nodes)
        if len(found)!=1 or found[0] not in list(recall.walk()): raise ValueError(ident+': recall requires one cue')
        cue=text(found[0]).strip()
        if not all(isinstance(c,str) for c in found[0].children) or not 1<=len(cue)<=RECALL_CUE_MAX or '$$' in cue: raise ValueError(ident+': cue must be 1-60 plain characters')
        if not any(n.tag=='p' and n is not found[0] and text(n).strip() for n in recall.walk()): raise ValueError(ident+': recall requires a reason paragraph')
        first=next((c for c in sums[0].children if isinstance(c,Node) and c.tag=='p'),None)
        if first is None or not text(first).strip().startswith('떠올릴 것:') or cue not in text(first): raise ValueError(ident+': summary must start with 떠올릴 것')
    retry=next(n for n in nodes if n.attrs.get('data-explanation')=='retry')
    if not 1<=sum(n.tag=='li' for n in retry.walk())<=3: raise ValueError(ident+': retry requires 1-3 items')
    if state!='verified':
        warns=' '.join(text(n) for n in nodes if 'warn' in n.attrs.get('class','').split())
        if ('답안 충돌' if state=='disputed' else '정답 미확정') not in warns: raise ValueError(ident+': missing uncertainty warning')

def load_explanations(manifest: dict, question_data: dict, author_root: Path) -> list[Explanation]:
    selected=[p for p in manifest['problems'] if p['status']=='included']
    rows=question_data.get('problems',[])
    if [p.get('id') for p in rows]!=[p['id'] for p in selected]: raise ValueError('Explanation question identity/order mismatch')
    result=[]
    for number,(p,row) in enumerate(zip(selected,rows),1):
        if row.get('number')!=str(number) or row.get('title')!=p.get('title',p['id']): raise ValueError(p['id']+': explanation number/title mismatch')
        path=within(author_root,p.get('explanation_fragment'))
        try:fragment=path.read_text(encoding='utf-8')
        except OSError as exc:raise ValueError(p['id']+': missing explanation fragment') from exc
        validate_fragment(fragment,p['id'],p['answer_status'],version=manifest.get('problem_explanation_version',1))
        result.append(Explanation(row,fragment))
    return result
