import {gradeStep, phaseForStep} from './engine.mjs';
import {renderDiagramSvg, layoutDiagramSvg, applyNetHighlights, escapeMarkup} from './diagram.mjs';
import {mountWidget} from './widgets.mjs';
import {setupPanels} from './panels.mjs';

const lesson = JSON.parse(document.getElementById('lesson-data').textContent);
const byId = id => document.getElementById(id);
const panels = setupPanels();
const states = lesson.steps.map(() => ({
  phase: 1, cues: new Set(), strategy: null, complete: false, bonusComplete: false,
  submission: null, feedback: null, cueMessage: '', strategyMessage: '',
}));
let current = 0, widget = null;
const templates = {'table-trace': '상태표 작성', 'wave-draw': '파형 작도', 'block-patch': '회로 결선', 'twin-diff': '두 회로의 출력 비교'};

function updateReturnLink() {
  const link = byId('note-link');
  let topic = lesson.topic_id;
  try {
    const origin = decodeURIComponent(location.hash.slice(1));
    if (lesson.extra_topic_ids?.includes(origin)) topic = origin;
  } catch (_) { /* An invalid URL fragment opens the primary topic. */ }
  link.setAttribute('href', link.getAttribute('href').split('#')[0] + '#' + topic);
}

const systemTheme = matchMedia('(prefers-color-scheme: dark)');
function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  byId('theme-toggle').setAttribute('aria-pressed', String(theme === 'dark'));
  byId('theme-toggle').setAttribute('aria-label', theme === 'dark' ? '밝은 테마로 전환' : '어두운 테마로 전환');
}
let followsSystem = false;
try { followsSystem = !['light', 'dark'].includes(localStorage.getItem('od-theme')); } catch (_) { followsSystem = true; }
applyTheme(document.documentElement.dataset.theme);
byId('theme-toggle').addEventListener('click', () => {
  const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  followsSystem = (theme === 'dark') === systemTheme.matches;
  try {
    if (followsSystem) localStorage.removeItem('od-theme');
    else localStorage.setItem('od-theme', theme);
  } catch (_) {}
  applyTheme(theme);
});
systemTheme.addEventListener('change', event => {
  if (followsSystem) applyTheme(event.matches ? 'dark' : 'light');
});
byId('strategy-open').addEventListener('click', () => {
  const options = byId('options');
  panels.open('left', options.querySelector('input:checked') ?? options.querySelector('input'));
});
window.addEventListener('hashchange', updateReturnLink);
updateReturnLink();

function changeStep(index) {
  panels.close();
  if (index === current) return;
  if (widget) states[current].submission = widget.getSubmission();
  current = index;
  renderWorkbench();
  byId('stage').scrollTop = 0;
}

const tabs = lesson.steps.map((step, index) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.dataset.stepTab = step.id;
  button.textContent = step.title;
  button.addEventListener('click', () => changeStep(index));
  byId('step-tabs').append(button);
  return button;
});

function renderScan(step, state) {
  const phase = step.phase1;
  byId('scan-heading').textContent = phase.prompt;
  byId('strategy').querySelector('legend').textContent = phase.start_prompt;
  byId('options').innerHTML = phase.start_options.map((option, i) =>
    `<label><input type="radio" name="start" value="${i}" ${state.strategy === i ? 'checked' : ''}>
    <span>${escapeMarkup(option)}</span></label>`).join('');
  byId('cue-count').textContent = `${state.cues.size} / ${phase.required_cues.length}`;
  byId('strategy-open').textContent = state.strategy === null ? '시작 답 고르기' : '선택 바꾸기';
  for (const el of byId('diagram-tray').querySelectorAll('[data-cue-id]')) {
    el.setAttribute('aria-pressed', String(state.cues.has(el.dataset.cueId)));
  }
  byId('cue-feedback').textContent = state.cueMessage;
  byId('phase1-feedback').textContent = state.strategyMessage;
  byId('phase1-submit').disabled = state.cues.size !== phase.required_cues.length || state.strategy === null;
}

function pickPart(part) {
  const state = states[current], step = lesson.steps[current];
  if (state.phase !== 1 || !part) return;
  const cue = step.diagram.cues.find(c => c.id === part.dataset.cueId);
  if (cue && step.phase1.required_cues.includes(cue.id)) {
    state.cues.add(cue.id);
    state.cueMessage = cue.hint ?? `${cue.label} 단서를 확인했습니다.`;
  } else {
    state.cueMessage = cue?.hint ?? `${cue?.label ?? part.dataset.part}의 값만으로는 첫 동작을 결정할 수 없습니다. 입력 조건을 다시 살펴보세요.`;
  }
  renderScan(step, state);
}
const tray = byId('diagram-tray');
tray.addEventListener('click', event => pickPart(event.target.closest('[data-part]')));
tray.addEventListener('keydown', event => {
  if (event.key !== 'Enter' && event.key !== ' ') return;
  const part = event.target.closest('[data-part]');
  if (part) { event.preventDefault(); pickPart(part); }
});
byId('options').addEventListener('change', event => {
  const state = states[current];
  state.strategy = Number(event.target.value);
  state.strategyMessage = '';
  byId('strategy-open').textContent = '선택 바꾸기';
  byId('phase1-feedback').textContent = '';
  byId('phase1-submit').disabled = state.cues.size !== lesson.steps[current].phase1.required_cues.length;
});
byId('phase1-submit').addEventListener('click', () => {
  const state = states[current], step = lesson.steps[current];
  if (state.strategy !== step.phase1.start_answer) {
    const labels = step.diagram.cues.filter(c => state.cues.has(c.id)).map(c => c.label);
    state.strategyMessage = `${labels.join(' · ')} 조건을 첫 입력에 적용해 다시 골라 보세요.`;
    byId('phase1-feedback').textContent = state.strategyMessage;
    return;
  }
  state.phase = 2;
  renderWorkbench();
  byId('work-heading').focus();
});

function showCounterexample(result) {
  const banner = byId('counterexample-banner'), readings = byId('net-readings');
  const mismatch = result?.firstMismatch;
  banner.hidden = !mismatch;
  readings.hidden = !mismatch || !Object.keys(result.highlightNets).length;
  widget?.showFeedback(result);
  applyNetHighlights(tray.querySelector('svg'), result?.highlightNets, mismatch?.missingTargets ?? mismatch?.conflictNets, result?.status);
  const step = lesson.steps[current];
  const diagram = (states[current].phase === 3 && step.phase3_variant?.diagram) || step.diagram;
  const noDrawing = !diagram.nodes.length && !diagram.wires.length && states[current].phase !== 1;
  tray.hidden = noDrawing;
  tray.closest('.diagram-pane').hidden = noDrawing;
  if (!mismatch) return;
  const m = mismatch, where = [];
  if (m.rowIndex != null) where.push(`${m.rowIndex + 1}행`);
  if (m.slotIndex != null) where.push(`구간 t${m.slotIndex}`);
  if (m.vectorIndex != null) where.push(`입력 벡터 ${m.vectorIndex + 1}`);
  if (m.scenarioId) where.push(phaseForStep(lesson.steps[current], states[current].phase === 3)
    .scenarios?.find(s => s.id === m.scenarioId)?.label ?? m.scenarioId);
  if (m.chainIndex != null) where.push(`인과 카드 ${m.chainIndex + 1}`);
  if (m.col) where.push(m.col);
  if (result.status !== 'incorrect') where.push(result.status.toUpperCase());
  const value = v => v == null ? '빈칸' : typeof v === 'boolean' ? (v ? '있음' : '없음') : v;
  const valueLabels = lesson.steps[current].template === 'block-patch' ?
    ['현재 결선의 값', '필요한 값'] : ['입력한 값', '회로의 값'];
  const diff = Object.hasOwn(m, 'expected') && m.chainIndex == null && m.scenarioId == null ?
    `<p>${valueLabels[0]} ${escapeMarkup(value(m.got))} · ${valueLabels[1]} ${escapeMarkup(value(m.expected))}</p>` : '';
  banner.innerHTML = `<strong>첫 반례${where.length ? ' · ' : ''}${escapeMarkup(where.join(' · '))}</strong>
    <p>${escapeMarkup(result.reason)}</p>${diff}`;
  const signals = Object.entries(result.highlightNets);
  const shorted = new Set(result.status === 'short' ? m.conflictNets : []);
  readings.innerHTML = '<strong>반례의 신호값</strong> ' + signals.map(([name, level]) =>
    `<span>${escapeMarkup(name)} = ${shorted.has(name) ? 'SHORT' : escapeMarkup(level)}</span>`).join(' ');
}

function showProgress() {
  const state = states[current];
  tabs.forEach((button, i) => {
    if (i === current) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
    button.toggleAttribute('data-complete', states[i].complete);
    button.setAttribute('aria-label', lesson.steps[i].title + (states[i].complete ? ' (완료)' : ''));
  });
  byId('step-progress').textContent = `완료 ${states.filter(s => s.complete).length} / ${states.length}`;
  byId('step-complete-bar').hidden = !state.feedback?.ok;
  byId('complete-label').textContent = state.bonusComplete ? '재도전 완료' : '실습 완료';
  document.querySelector('[data-bonus-trigger]').hidden = !lesson.steps[current].phase3_variant || state.phase === 3;
}

// Keep horizontal travel discoverable when a diagram or table exceeds its local pane.
function updateScrollHints() {
  for (const el of document.querySelectorAll('[data-scroll-hint]')) {
    const wide = el.clientWidth > 0 && el.scrollWidth > el.clientWidth;
    const hint = byId(el.dataset.scrollHint);
    hint.hidden = !wide;
    if (wide) {
      el.tabIndex = 0;
      el.setAttribute('aria-describedby', hint.id);
    } else {
      el.removeAttribute('tabindex');
      el.removeAttribute('aria-describedby');
    }
  }
}
const scrollObserver = new ResizeObserver(updateScrollHints);
function observeScrollTrays() {
  scrollObserver.disconnect();
  for (const el of document.querySelectorAll('[data-scroll-hint]')) {
    scrollObserver.observe(el);
    if (el.firstElementChild) scrollObserver.observe(el.firstElementChild);
  }
  updateScrollHints();
}

function renderWorkbench() {
  const state = states[current], step = lesson.steps[current];
  const bonus = state.phase === 3, scan = state.phase === 1;
  const phase = phaseForStep(step, bonus);
  byId('wb-root').dataset.phase = state.phase;
  byId('wb-root').dataset.template = step.template;
  byId('strategy').hidden = !scan;
  const detail = scan ? step.phase1.detail : phase.detail;
  byId('phase-detail').textContent = detail ?? '';
  byId('phase-detail').hidden = !detail;
  byId('phase1-pane').hidden = !scan;
  byId('phase2-pane').hidden = scan;
  byId('cue-count').hidden = !scan;
  const pane = scan ? byId('phase1-pane') : byId('phase2-pane');
  const before = scan ? pane.querySelector('.scan-actions') : step.template === 'block-patch' ? byId('widget') : null;
  pane.insertBefore(tray.closest('.diagram-pane'), before);
  const diagram = bonus && phase.diagram ? phase.diagram : step.diagram;
  tray.innerHTML = renderDiagramSvg(diagram, {clues: scan});
  tray.hidden = false;
  tray.closest('.diagram-pane').hidden = false;
  layoutDiagramSvg(tray.querySelector('svg'));
  widget = null;
  if (scan) {
    byId('widget').replaceChildren();
    renderScan(step, state);
  } else {
    byId('work-heading').textContent = phase.prompt ?? templates[step.template];
    byId('work-heading').tabIndex = -1;
    widget = mountWidget(byId('widget'), step, {
      svg: tray.querySelector('svg'),
      onChange() {
        state.feedback = null;
        showCounterexample(null);
        showProgress();
      },
    }, {bonus, submission: state.submission});
  }
  showCounterexample(state.feedback);
  showProgress();
  observeScrollTrays();
}

byId('check-answer').addEventListener('click', () => {
  const state = states[current], bonus = state.phase === 3;
  state.feedback = gradeStep(lesson.steps[current], widget.getSubmission(), bonus);
  if (state.feedback.ok) {
    state.complete = true;
    if (bonus) state.bonusComplete = true;
  }
  showCounterexample(state.feedback);
  showProgress();
  if (!state.feedback.ok) panels.open('right');
});

document.querySelector('[data-bonus-trigger]').addEventListener('click', () => {
  const state = states[current];
  Object.assign(state, {phase: 3, feedback: null, submission: null});
  renderWorkbench();
  byId('work-heading').focus();
});
renderWorkbench();
