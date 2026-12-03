"""Prepare a new owned-file stage without changing existing learning materials."""
from pathlib import Path
import json,shutil,re
from .manifest import load_manifest,output_names,DATA,VENDOR_DIR,sync_shared_vendor
from .explanation_content import within,CHECK_KEYS,explanation_sections
from .explanation_render import (
    PROBLEM_PANEL_ASSETS, PROBLEM_PANEL_FIRST_EXPERIMENT, copy_problem_panel_assets, write_explanations,
)
from .workbook_render import read_workbook_payload, workbook_source_path

def _sync_css_block(template: Path, common: Path, block_name: str) -> None:
    pattern=rf'    /\* {block_name}:start \*/.*?/\* {block_name}:end \*/\n'
    block=re.search(pattern,common.read_text(encoding='utf-8'),re.S)
    if not block:raise ValueError('Missing explanation CSS block: '+block_name)
    source=template.read_text(encoding='utf-8')
    if re.search(pattern,source,re.S):source=re.sub(pattern,lambda _:block.group(),source,flags=re.S)
    else:
        marker='    /* 위젯 */'
        if marker not in source:raise ValueError('Missing explanation CSS insertion marker')
        source=source.replace(marker,block.group()+'\n'+marker,1)
    template.write_text(source,encoding='utf-8')

def prepare_explanation_stage(folder: Path, author_root: Path, stage: Path, *, sync_explanation_template: bool = False, explanation_version: int = 3, problem_panel: bool = False) -> Path:
    folder,author_root,stage=map(lambda p:Path(p).resolve(),(folder,author_root,stage))
    if stage.exists() or stage.is_relative_to(folder) or folder.is_relative_to(stage):raise ValueError('Existing/overlapping explanation stage')
    m=load_manifest(folder/DATA/'manifest.json')
    problem_panel = problem_panel or m['experiment'] >= PROBLEM_PANEL_FIRST_EXPERIMENT
    explanation_sections(explanation_version)
    m['problem_explanation_version']=explanation_version
    if m.get('review_presentation_version')!=2:raise ValueError('Explanations require workbook version 2')
    owned=m.get('generated_files',[])
    for relative in owned:
        if not within(folder,relative).is_file():raise ValueError('Missing owned file: '+relative)
    names=output_names(m['experiment'],review_presentation_version=2,problem_explanation_version=m['problem_explanation_version'])
    new_paths=[names['explanation_html'],DATA+'/'+names['explanation_md']]
    if problem_panel:
        new_paths.extend(f'{DATA}/assets/{name}' for name in PROBLEM_PANEL_ASSETS)
    for p in m['problems']:
        if p['status']=='included':
            p['explanation_fragment']=f'problem-explanations/{p["id"]}.html'
            new_paths.append(DATA+'/'+p['explanation_fragment'])
    for f in author_root.rglob('*'):
        if f.is_symlink():raise ValueError('Symlink explanation authoring file')
        if f.is_file():new_paths.append(DATA+'/problem-explanations/'+f.relative_to(author_root).as_posix())
    for relative in new_paths:
        if within(folder,relative).exists() and relative not in owned:raise ValueError('User explanation file collision: '+relative)
    question=read_workbook_payload(workbook_source_path(folder,m,'question'))
    # Validate before any stage is written; author_root contains the per-question files.
    from .explanation_content import load_explanations
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        wrapped=Path(temp)/'problem-explanations';shutil.copytree(author_root,wrapped)
        load_explanations(m,question,Path(temp))
        stage.mkdir(parents=True)
        if (folder.parent/VENDOR_DIR).is_dir():
            sync_shared_vendor(folder.parent/VENDOR_DIR,stage.parent/VENDOR_DIR)
        for relative in owned:
            target=stage/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(folder/relative,target)
        if problem_panel:
            copy_problem_panel_assets(stage / DATA / 'assets')
        if sync_explanation_template or explanation_version == 3:
            template=stage/DATA/'assets/note-template.html'
            common=Path(__file__).resolve().parents[3]/'.claude/skills/logic-lab-review-pack/assets/note-template.html'
            if sync_explanation_template:
                _sync_css_block(template, common, 'explanation-table-layout')
            _sync_css_block(template, common, 'explanation-v3')
        write_explanations(m,question,Path(temp),stage,stage/DATA/'assets')
        report=author_root/'검증결과.md'
        if report.is_file():shutil.copy2(report,stage/DATA/'problem-explanations/검증결과.md')
    m['explanation_checks']=dict.fromkeys(CHECK_KEYS,'not_run')
    m['generated_files']=sorted(p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file())
    (stage/DATA/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    from .checks import check_pack
    errors=check_pack(stage)
    if errors:raise ValueError('\n'.join(errors))
    return stage
