import {CELL_TOKENS, phaseForStep} from './engine.mjs';
import {escapeMarkup} from './diagram.mjs';

function traceWidget(container, phase, callbacks, saved) {
  const tokens = phase.allowed_tokens ?? CELL_TOKENS;
  const answers = phase.rows.map((_, i) => Object.assign(Object.create(null), saved?.rows?.[i]));
  const head = phase.columns.map(col => `<th scope="col">${escapeMarkup(col)}</th>`).join('');
  const rows = phase.rows.map((row, i) => {
    const cells = phase.columns.map(col => {
      if (!phase.editable_cols.includes(col)) {
        const source = row.display && Object.hasOwn(row.display, col) ? row.display : row.inputs;
        return `<td>${escapeMarkup(Object.hasOwn(source, col) ? source[col] : '—')}</td>`;
      }
      return `<td><button type="button" class="answer-cell" data-cell-row="${i}" data-cell-col="${escapeMarkup(col)}"></button></td>`;
    }).join('');
    return `<tr><th scope="row">${i + 1}</th>${cells}</tr>`;
  }).join('');
  container.innerHTML = `<p class="widget-instruction">빈칸을 선택하고 값을 입력하세요.</p>
    <div class="widget-scroll"><table class="trace-table"><thead><tr><th scope="col">행</th>${head}</tr></thead>
    <tbody>${rows}</tbody></table></div>
    <div class="keypad" role="group" aria-label="셀 입력">${tokens.map(token =>
      `<button type="button" data-token="${escapeMarkup(token)}">${escapeMarkup(token)}</button>`).join('')}</div>`;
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
      `<td>${sampleLine(trace[i], trace[i - 1])}<span class="sr-only">${trace[i]}</span></td>`).join('')}</tr>`).join('');
  const outputs = channels.map(({name}) => `<tr class="wave-out"><th scope="row">${escapeMarkup(name)}</th>${slots.map(i =>
    `<td><button type="button" data-channel="${escapeMarkup(name)}" data-wave-seg="${i}"></button></td>`).join('')}</tr>`).join('');
  container.innerHTML = `<p class="widget-instruction">유효한 시점에 마커를 찍고, 출력 구간을 눌러 레벨을 바꾸세요.</p>
    <div class="widget-scroll"><table class="wave-table"><thead><tr><th scope="col">시점</th>
    ${slots.map(i => `<th scope="col">t${i}</th>`).join('')}</tr></thead><tbody>
    <tr><th scope="row">마커</th>${slots.map(i =>
      `<td><button type="button" data-wave-marker="${i}" aria-label="t${i} 마커">│</button></td>`).join('')}</tr>
    ${input}${outputs}</tbody></table></div>`;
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

export function mountWidget(container, step, callbacks = {}, options = {bonus: false}) {
  const phase = phaseForStep(step, options.bonus);
  switch (step.template) {
    case 'table-trace': return traceWidget(container, phase, callbacks, options.submission);
    case 'wave-draw': return waveWidget(container, phase, callbacks, options.submission);
    default: throw new Error('지원하지 않는 작업대 형식입니다.');
  }
}
