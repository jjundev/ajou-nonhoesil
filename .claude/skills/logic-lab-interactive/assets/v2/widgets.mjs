import {CELL_TOKENS, phaseForStep} from './engine.mjs';
import {drawPatchWires, escapeMarkup} from './diagram.mjs';

const Q_VALUES = ['0', '1'];

function inlineQCell(row) {
  return `<td><div class="q-choices" role="group" aria-label="${row + 1}행 Q" data-q-answer-row="${row}">
    ${Q_VALUES.map(value => `<button type="button" data-q-row="${row}" data-q-value="${value}"
      aria-label="${row + 1}행 Q = ${value}" aria-pressed="false">${value}</button>`).join('')}
    </div></td>`;
}

function bindInlineQ(container, callbacks, answers) {
  const groups = [...container.querySelectorAll('[data-q-answer-row]')];
  const buttons = groups.map(group => [...group.querySelectorAll('button')]);
  function paint(row) {
    buttons[row].forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.qValue === answers[row].Q));
    });
  }
  function setAnswer(row, value) {
    answers[row].Q = value;
    paint(row);
    callbacks.onChange?.();
  }
  function focusRow(row) {
    const choices = buttons[row];
    if (choices) (choices.find(button => button.getAttribute('aria-pressed') === 'true') ?? choices[0]).focus();
  }
  buttons.forEach((choices, row) => {
    paint(row);
    choices.forEach(button => button.addEventListener('click', () => setAnswer(row, button.dataset.qValue)));
    groups[row].addEventListener('keydown', event => {
      if (event.ctrlKey || event.altKey || event.metaKey) return;
      if (Q_VALUES.includes(event.key)) {
        event.preventDefault();
        setAnswer(row, event.key);
        if (row + 1 < groups.length) focusRow(row + 1);
        else focusRow(row);
      } else if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
        event.preventDefault();
        focusRow(row + (event.key === 'ArrowDown' ? 1 : -1));
      } else if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
        event.preventDefault();
        choices[event.key === 'ArrowRight' ? 1 : 0].focus();
      }
    });
  });
  return {
    getSubmission: () => ({rows: answers}),
    showFeedback(result) {
      const mismatch = result?.firstMismatch;
      groups.forEach((group, row) => group.toggleAttribute('data-mismatch',
        mismatch?.rowIndex === row && mismatch?.col === 'Q'));
    },
    reset() {
      answers.forEach((_, row) => {
        answers[row] = Object.create(null);
        paint(row);
      });
      this.showFeedback(null);
    },
  };
}

function traceWidget(container, phase, callbacks, saved) {
  const tokens = phase.allowed_tokens ?? CELL_TOKENS;
  const inlineQ = phase.rows.length === 8 && phase.editable_cols.length === 1 && phase.editable_cols[0] === 'Q'
    && tokens.length === Q_VALUES.length && Q_VALUES.every(value => tokens.includes(value));
  const answers = phase.rows.map((_, i) => Object.assign(Object.create(null), saved?.rows?.[i]));
  const head = phase.columns.map(col => `<th scope="col">${escapeMarkup(col)}</th>`).join('');
  const rows = phase.rows.map((row, i) => {
    const cells = phase.columns.map(col => {
      if (!phase.editable_cols.includes(col)) {
        const source = row.display && Object.hasOwn(row.display, col) ? row.display : row.inputs;
        return `<td>${escapeMarkup(Object.hasOwn(source, col) ? source[col] : '—')}</td>`;
      }
      if (inlineQ) return inlineQCell(i);
      return `<td><button type="button" class="answer-cell" data-cell-row="${i}" data-cell-col="${escapeMarkup(col)}"></button></td>`;
    }).join('');
    return `<tr><th scope="row">${i + 1}</th>${cells}</tr>`;
  }).join('');
  const controls = inlineQ ? '<p class="widget-instruction">각 행에서 0 또는 1을 고르세요. 숫자 키를 누르면 다음 행으로 이동합니다.</p>'
    : `<div class="keypad" role="group" aria-label="셀 입력">${tokens.map(token =>
      `<button type="button" data-token="${escapeMarkup(token)}">${escapeMarkup(token)}</button>`).join('')}</div>
    <p class="widget-instruction">방향키로 칸을 옮길 수 있습니다.</p>`;
  container.innerHTML = `<p class="scroll-hint" id="widget-scroll-hint" hidden>↔ 표 좌우 스크롤</p>
    <div class="widget-scroll" data-scroll-hint="widget-scroll-hint"><table class="trace-table${inlineQ ? ' trace-table-inline-q' : ''}"><thead><tr><th scope="col">행</th>${head}</tr></thead>
    <tbody>${rows}</tbody></table></div>${controls}`;
  if (inlineQ) return bindInlineQ(container, callbacks, answers);
  const cells = [...container.querySelectorAll('[data-cell-row]')];
  let active;
  function select(el) {
    if (active) active.removeAttribute('data-active');
    active = el;
    active.dataset.active = '';
  }
  function paint(el) {
    const {cellRow, cellCol} = el.dataset;
    const value = answers[cellRow][cellCol];
    el.textContent = value ?? '·';
    el.setAttribute('aria-label', `${Number(cellRow) + 1}행 ${cellCol}, ${value ?? '빈칸'}`);
  }
  function setAnswer(token) {
    if (!tokens.includes(token)) return;
    answers[active.dataset.cellRow][active.dataset.cellCol] = token;
    paint(active);
    callbacks.onChange?.();
  }
  const shortcuts = {'0': '0', '1': '1', q: 'Q(t−1)', n: 'Q′(t−1)', x: 'X', z: 'Z'};
  const moves = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]};
  const visibleCols = phase.columns.filter(col => phase.editable_cols.includes(col));
  for (const cell of cells) {
    paint(cell);
    cell.addEventListener('focus', () => select(cell));
    cell.addEventListener('click', () => select(cell));
    cell.addEventListener('keydown', event => {
      if (event.ctrlKey || event.altKey || event.metaKey) return;
      const token = shortcuts[event.key.toLowerCase()];
      if (token) {
        event.preventDefault();
        setAnswer(token);
      } else if (Object.hasOwn(moves, event.key)) {
        event.preventDefault();
        const [dr, dc] = moves[event.key];
        const row = Number(cell.dataset.cellRow) + dr;
        const col = visibleCols[visibleCols.indexOf(cell.dataset.cellCol) + dc];
        cells.find(el => Number(el.dataset.cellRow) === row && el.dataset.cellCol === col)?.focus();
      }
    });
  }
  select(cells[0]);
  for (const key of container.querySelectorAll('[data-token]')) {
    key.addEventListener('click', () => { setAnswer(key.dataset.token); active.focus(); });
  }
  return {
    getSubmission: () => ({rows: answers}),
    showFeedback(result) {
      const m = result?.firstMismatch;
      cells.forEach(el => el.toggleAttribute('data-mismatch',
        m?.rowIndex === Number(el.dataset.cellRow) && m?.col === el.dataset.cellCol));
    },
    reset() {
      answers.forEach((_, i) => { answers[i] = Object.create(null); });
      cells.forEach(paint);
      select(cells[0]);
      this.showFeedback(null);
    },
  };
}

function waveWidget(container, phase, callbacks, saved) {
  const slots = Array.from({length: phase.slots}, (_, i) => i);
  const channels = phase.outputs ?? [{name: phase.output_name, initial_level: phase.initial_level}];
  const initialLevels = new Map(channels.map(ch => [ch.name, ch.initial_level]));
  const levels = phase.allow_z ? ['0', '1', 'Z'] : ['0', '1'];
  const markers = new Set(saved?.markers);
  const segments = Object.fromEntries(channels.map(({name, initial_level}) => {
    const prior = phase.outputs ? saved?.segments?.[name] : saved?.segments;
    return [name, slots.map(i => String(prior?.[i] ?? initial_level))];
  }));
  function sampleLine(level, previous, first = false) {
    const y = {'0': 28, '1': 8, Z: 18};
    const start = first ? 1 : 0;
    const cls = String(level) === 'Z' ? 'sample high-z' : 'sample';
    return `<svg class="sample-line" width="60" height="36" aria-hidden="true">
      <path class="${cls}" d="M${start} ${y[previous ?? level]} V${y[level]}"/>
      <line class="${cls}" x1="${start}" x2="100%" y1="${y[level]}" y2="${y[level]}"/></svg>`;
  }
  const input = phase.inputs.map(({name, levels: trace}) =>
    `<tr><th scope="row">${escapeMarkup(name)}</th>${slots.map(i =>
      `<td>${sampleLine(trace[i], i === 0 ? phase.initial_inputs?.[name] : trace[i - 1], i === 0)}<span class="sr-only">${trace[i]}</span></td>`).join('')}</tr>`).join('');
  const outputs = channels.map(({name}) => `<tr class="wave-out"><th scope="row">${escapeMarkup(name)}</th>${slots.map(i =>
    `<td><button type="button" data-channel="${escapeMarkup(name)}" data-wave-seg="${i}"></button></td>`).join('')}</tr>`).join('');
  container.innerHTML = `<p class="scroll-hint" id="widget-scroll-hint" hidden>↔ 파형 좌우 스크롤</p>
    <div class="widget-scroll" data-scroll-hint="widget-scroll-hint"><table class="wave-table"><thead><tr><th scope="col">시점</th>
    ${slots.map(i => `<th scope="col">t${i}</th>`).join('')}</tr></thead><tbody>
    <tr><th scope="row">마커</th>${slots.map(i =>
      `<td><button type="button" data-wave-marker="${i}" aria-label="t${i} 마커">│</button></td>`).join('')}</tr>
    ${input}${outputs}</tbody></table></div>
    <p class="widget-instruction">출력 칸을 누를 때마다 레벨이 바뀝니다.</p>`;
  const marks = [...container.querySelectorAll('[data-wave-marker]')];
  const buttons = [...container.querySelectorAll('[data-wave-seg]')];
  function paint() {
    marks.forEach((el, i) => {
      el.setAttribute('aria-pressed', String(markers.has(i)));
      el.textContent = markers.has(i) ? '▼' : '┆';
    });
    buttons.forEach(el => {
      const {channel, waveSeg} = el.dataset;
      const trace = segments[channel], level = trace[waveSeg];
      const first = Number(waveSeg) === 0;
      el.innerHTML = sampleLine(level, first ? initialLevels.get(channel) : trace[waveSeg - 1], first) + `<span class="wave-value">${level}</span>`;
      el.setAttribute('aria-label', `${channel} t${waveSeg}, 레벨 ${level}`);
    });
    for (const row of container.querySelectorAll('tbody tr')) {
      slots.forEach(i => row.cells[i + 1].toggleAttribute('data-marked', markers.has(i)));
    }
  }
  marks.forEach((el, i) => el.addEventListener('click', () => {
    if (markers.has(i)) markers.delete(i);
    else markers.add(i);
    paint();
    callbacks.onChange?.();
  }));
  buttons.forEach(el => el.addEventListener('click', () => {
    const {channel, waveSeg} = el.dataset, trace = segments[channel];
    trace[waveSeg] = levels[(levels.indexOf(trace[waveSeg]) + 1) % levels.length];
    paint();
    callbacks.onChange?.();
  }));
  paint();
  return {
    getSubmission: () => ({markers: [...markers].sort((a, b) => a - b),
      segments: phase.outputs ? segments : segments[phase.output_name]}),
    showFeedback(result) {
      const m = result?.firstMismatch;
      for (const el of [...marks, ...buttons]) {
        el.toggleAttribute('data-mismatch', m?.slotIndex === Number(el.dataset.waveMarker ?? el.dataset.waveSeg)
          && m?.col === el.dataset.channel);
      }
    },
    reset() {
      markers.clear();
      channels.forEach(({name, initial_level}) => segments[name].fill(String(initial_level)));
      paint();
      this.showFeedback(null);
    },
  };
}

function patchWidget(container, phase, callbacks, saved) {
  const {svg} = callbacks;
  const ports = new Map([...svg.querySelectorAll('[data-port]')].map(el => [el.dataset.port, el]));
  const {sources, targets} = phase.candidate_ports;
  const wires = (saved?.wires ?? []).map(pair => [...pair]);
  let selected = null;
  const label = id => ports.get(id).querySelector('.pin-name').textContent;
  const buttons = (ids, role) => ids.map(id =>
    `<button type="button" data-patch-${role}="${escapeMarkup(id)}">${escapeMarkup(label(id))}</button>`).join('');
  container.innerHTML = `<div class="patch-controls"><fieldset><legend>출발 단자</legend><div>${buttons(sources, 'source')}</div></fieldset>
    <fieldset><legend>도착 단자</legend><div>${buttons(targets, 'target')}</div></fieldset></div>
    <p class="widget-instruction">같은 두 단자를 다시 선택하면 선이 빠집니다.</p>
    <p class="patch-summary" role="status"></p><button type="button" id="reset-widget">결선 초기화</button>`;
  const controls = new Map([...container.querySelectorAll('[data-patch-source], [data-patch-target]')]
    .map(el => [el.dataset.patchSource ?? el.dataset.patchTarget, el]));
  const summary = container.querySelector('.patch-summary');
  function paint() {
    for (const [id, button] of controls) {
      const source = sources.includes(id);
      const active = source ? selected === id : wires.some(([a, b]) => a === selected && b === id);
      const disabled = !source && selected === null;
      button.setAttribute('aria-pressed', String(active));
      button.disabled = disabled;
      const terminal = ports.get(id);
      terminal.setAttribute('aria-pressed', String(active));
      terminal.setAttribute('aria-disabled', String(disabled));
    }
    const connections = wires.map(([a, b]) => `${label(a)} → ${label(b)}`);
    summary.textContent = (selected === null ? '' : `출발 ${label(selected)} 선택. `) +
      (wires.length ? `현재 결선 ${connections.join(', ')}` : '연결된 선이 없습니다.');
  }
  function activate(id) {
    if (sources.includes(id)) {
      selected = id === selected ? null : id;
    } else {
      if (selected === null) return;
      const index = wires.findIndex(([a, b]) => a === selected && b === id);
      if (index < 0) wires.push([selected, id]);
      else wires.splice(index, 1);
      selected = null;
      drawPatchWires(svg, wires, ports);
      callbacks.onChange?.();
    }
    paint();
  }
  for (const [id, button] of controls) {
    button.addEventListener('click', () => activate(id));
    const terminal = ports.get(id);
    terminal.setAttribute('role', 'button');
    terminal.setAttribute('tabindex', '0');
    terminal.setAttribute('aria-label', `${sources.includes(id) ? '출발' : '도착'} 단자 ${label(id)}`);
    terminal.addEventListener('click', () => activate(id));
    terminal.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        activate(id);
      }
    });
  }
  function reset() {
    selected = null;
    wires.length = 0;
    drawPatchWires(svg, wires, ports);
    paint();
    callbacks.onChange?.();
  }
  container.querySelector('#reset-widget').addEventListener('click', reset);
  drawPatchWires(svg, wires, ports);
  paint();
  return {
    getSubmission: () => ({wires}),
    showFeedback(result) {
      const missing = result?.firstMismatch?.missingTargets ?? [];
      for (const id of targets) controls.get(id).toggleAttribute('data-mismatch', missing.includes(id));
    },
    reset,
  };
}

function twinWidget(container, phase, callbacks, saved) {
  let scenarioId = saved?.scenarioId ?? null;
  container.innerHTML = `<fieldset class="scenario-options"><legend>경계 입력</legend>${phase.scenarios.map(s =>
      `<button type="button" data-diff-scenario="${escapeMarkup(s.id)}">${escapeMarkup(s.label)}</button>`).join('')}</fieldset>
    <div id="diff-result" role="status"></div>
    <fieldset class="chain-controls"><legend>동작 순서</legend>${phase.chain_slots.map((slot, i) =>
      `<label>${escapeMarkup(slot.label)}<select data-chain-slot="${i}"><option value="">선택하세요</option>
      ${slot.options.map((option, j) => `<option value="${j}">${escapeMarkup(option)}</option>`).join('')}</select></label>`).join('')}</fieldset>`;
  const result = container.querySelector('#diff-result');
  const scenarios = [...container.querySelectorAll('[data-diff-scenario]')];
  const chain = [...container.querySelectorAll('[data-chain-slot]')];
  function paint() {
    const s = phase.scenarios.find(scenario => scenario.id === scenarioId);
    scenarios.forEach(el => el.setAttribute('aria-pressed', String(el.dataset.diffScenario === scenarioId)));
    result.hidden = !s;
    if (!s) { result.replaceChildren(); return; }
    // Both authored traces have already been verified against the executable models by the loader.
    const first = s.expectedA.findIndex((v, i) => String(v) !== String(s.expectedB[i]));
    const slot = first < 0 ? s.inputs.length - 1 : first;
    const state = side => {
      const name = escapeMarkup(phase['model' + side].output);
      const value = escapeMarkup(s['expected' + side][slot]);
      const description = s['state' + side];
      return `<div><span>회로 ${side}</span><strong>${name} = ${value}</strong>
        ${description ? `<small>${escapeMarkup(description)}</small>` : ''}</div>`;
    };
    result.innerHTML = `<p>${first < 0 ? '모든 구간에서 출력 일치' : '첫 차이'} · t${slot}</p>
      <div class="twin-values">${state('A')}${state('B')}</div>`;
  }
  scenarios.forEach(el => el.addEventListener('click', () => {
    scenarioId = el.dataset.diffScenario;
    paint();
    callbacks.onChange?.();
  }));
  chain.forEach((el, i) => {
    el.value = String(saved?.chain?.[i] ?? '');
    el.addEventListener('change', () => callbacks.onChange?.());
  });
  paint();
  return {
    getSubmission: () => ({scenarioId, chain: chain.map(el => el.value === '' ? null : Number(el.value))}),
    showFeedback(result) {
      const mismatch = result?.firstMismatch;
      scenarios.forEach(el => el.toggleAttribute('data-mismatch', mismatch?.scenarioId === el.dataset.diffScenario
        && mismatch.chainIndex == null));
      chain.forEach((el, i) => el.toggleAttribute('data-mismatch', mismatch?.chainIndex === i));
    },
    reset() {
      scenarioId = null;
      chain.forEach(el => { el.value = ''; });
      paint();
      this.showFeedback(null);
    },
  };
}

export function mountWidget(container, step, callbacks = {}, options = {bonus: false}) {
  const phase = phaseForStep(step, options.bonus);
  switch (step.template) {
    case 'table-trace': return traceWidget(container, phase, callbacks, options.submission);
    case 'wave-draw': return waveWidget(container, phase, callbacks, options.submission);
    case 'block-patch': return patchWidget(container, phase, callbacks, options.submission);
    case 'twin-diff': return twinWidget(container, phase, callbacks, options.submission);
    default: throw new Error('지원하지 않는 작업대 형식입니다.');
  }
}
