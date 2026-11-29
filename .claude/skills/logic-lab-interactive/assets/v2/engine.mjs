export const CELL_TOKENS = ['0', '1', 'Q(t−1)', 'Q′(t−1)', 'X', 'Z', '금지(1,1)'];

export function evalBoolean(expr, env) {
  const tokens = [...expr.matchAll(/[A-Za-z][A-Za-z0-9_]*|[()'+·⊕]/g)];
  // Python str.strip() also treats U+001C–001F as whitespace and leaves BOM intact.
  const onlyWhitespace = /^[\p{White_Space}\u001C-\u001F]*$/u;
  let end = 0;
  for (const token of tokens) {
    if (!onlyWhitespace.test(expr.slice(end, token.index))) throw new Error('식에 알 수 없는 문자가 있습니다.');
    end = token.index + token[0].length;
  }
  if (!onlyWhitespace.test(expr.slice(end))) throw new Error('식에 알 수 없는 문자가 있습니다.');
  let index = 0;
  const peek = () => tokens[index]?.[0];
  const take = () => tokens[index++]?.[0];
  function factor() {
    const token = take();
    let value;
    if (token === '(') {
      value = or();
      if (take() !== ')') throw new Error('닫는 괄호가 필요합니다.');
    } else {
      if (!/^[A-Za-z]/.test(token ?? '') || !Object.hasOwn(env, token)) throw new Error('식에 정의되지 않은 변수가 있습니다.');
      value = env[token] ? 1 : 0;
    }
    while (peek() === "'") {
      take();
      value = 1 - value;
    }
    return value;
  }
  function and() {
    let value = factor();
    while (peek() === '·') {
      take();
      value &= factor();
    }
    return value;
  }
  function xor() {
    let value = and();
    while (peek() === '⊕') {
      take();
      value ^= and();
    }
    return value;
  }
  function or() {
    let value = xor();
    while (peek() === '+') {
      take();
      value |= xor();
    }
    return value;
  }
  const value = or();
  if (peek() !== undefined) throw new Error('식 끝에 남은 토큰이 있습니다.');
  return value;
}

function ruleAt(rules, prevState, prevInputs, nextInputs) {
  return rules.find(rule => {
    if (!Object.entries(rule.when).every(([pin, value]) => nextInputs[pin] === value)) return false;
    if (!Object.entries(rule.when_state ?? {}).every(([pin, value]) => String(prevState[pin]) === String(value))) {
      return false;
    }
    if (!rule.edge) return true;
    const {pin, dir} = rule.edge;
    return (dir === 'falling' && prevInputs[pin] === 1 && nextInputs[pin] === 0) ||
      (dir === 'rising' && prevInputs[pin] === 0 && nextInputs[pin] === 1);
  });
}

function ruleToken(value, previous) {
  if (value === 'hold') return ['0', '1', 'Q′(t−1)'].includes(previous) ? previous : 'Q(t−1)';
  if (value === 'toggle') return {'0': '1', '1': '0', 'Q′(t−1)': 'Q(t−1)'}[previous] ?? 'Q′(t−1)';
  return String(value);
}

export function evalRuleTable(rules, prevState, prevInputs, nextInputs) {
  const rule = ruleAt(rules, prevState, prevInputs, nextInputs);
  if (!rule) throw new Error('입력에 맞는 동작 규칙이 없습니다.');
  const outputs = Object.fromEntries(Object.entries(rule.outputs).map(([name, value]) =>
    [name, ruleToken(value, String(prevState[name]))]));
  const saved = Object.fromEntries(Object.entries(prevState).map(([name, value]) => [name, String(value)]));
  return {outputs, nextState: {...saved, ...outputs}, ruleId: rule.id, reason: rule.reason};
}

const GATE_REASONS = {
  ok: '회로가 안정되었습니다.',
  forbidden: '보수 출력이 같은 값이 되었습니다.',
  short: '같은 넷의 구동기들이 0과 1을 동시에 내보냅니다.',
  oscillation: '되먹임 회로의 값이 안정되지 않습니다.',
};

const isLogicBit = level => level === '0' || level === '1';

function gateValue(kind, levels) {
  if (kind === 'TRI_LOW' || kind === 'TRI_HIGH') {
    const enabled = kind === 'TRI_LOW' ? '0' : '1';
    const [data, enable] = levels;
    if (!isLogicBit(enable)) return null;
    if (enable !== enabled) return 'Z';
    return data;
  }
  if (kind === 'BUF') return isLogicBit(levels[0]) ? levels[0] : null;
  if ((kind === 'AND' || kind === 'NAND') && levels.includes('0')) return kind === 'AND' ? '0' : '1';
  if ((kind === 'OR' || kind === 'NOR') && levels.includes('1')) return kind === 'OR' ? '1' : '0';
  if (!levels.every(isLogicBit)) return null;
  if (kind === 'XOR') return String(levels.filter(level => level === '1').length % 2);
  if (kind === 'NOT') return levels[0] === '1' ? '0' : '1';
  // AND/NAND now have all ones; OR/NOR have all zeros.
  return kind === 'AND' || kind === 'NOR' ? '1' : '0';
}

function unresolvedFeedback(dependencies, snapshot) {
  // A closed unknown loop can persist. An open input can instead make a latch indeterminate.
  let pending = new Set(dependencies.keys());
  while (pending.size) {
    const remaining = new Set([...pending].filter(name => {
      const pins = [...dependencies.get(name)];
      return pins.some(pin => pending.has(pin)) && pins.every(pin => isLogicBit(snapshot.get(pin)) || pending.has(pin));
    }));
    if (remaining.size === pending.size) break;
    pending = remaining;
  }
  return pending;
}

export function evalGateNet(net, wires, inputs, prevState = {}, maxIters = 8) {
  return solveGateNet(net, wires, inputs, prevState, maxIters);
}

function solveGateNet(net, wires, inputs, prevState, maxIters, patchTargets) {
  const names = new Set([...net.inputs, ...(net.nets ?? [])]);
  for (const gate of net.gates) {
    for (const name of [...gate.in, gate.out]) names.add(name);
  }
  const parents = new Map([...names].map(name => [name, name]));
  function root(name) {
    if (!parents.has(name)) throw new Error('등록되지 않은 넷입니다.');
    while (parents.get(name) !== name) name = parents.get(name);
    return name;
  }
  const connections = [...(net.wires ?? []), ...wires];
  for (const [source, target] of connections) {
    parents.set(root(target), root(source));
  }
  const groups = new Map([...names].map(name => [name, root(name)]));
  const constants = new Map();
  if (Object.keys(inputs).length !== net.inputs.length || net.inputs.some(name => ![0, 1].includes(inputs[name]))) {
    throw new Error('등록된 입력 핀 전체에 0 또는 1을 지정하세요.');
  }
  function addLevel(map, name, value) {
    const group = root(name);
    if (!map.has(group)) map.set(group, new Set());
    map.get(group).add(String(value));
  }
  for (const [name, value] of Object.entries(inputs)) addLevel(constants, name, value);
  const guesses = new Map();
  for (const [name, value] of Object.entries(prevState)) addLevel(guesses, name, value);
  const gates = net.gates.map(gate => ({kind: gate.kind, pins: gate.in.map(root), out: root(gate.out)}));
  const driven = new Set(gates.map(gate => gate.out));
  let snapshot = new Map();
  for (const group of new Set(groups.values())) {
    const values = constants.get(group) ?? guesses.get(group);
    snapshot.set(group, values?.size === 1 ? [...values][0] : driven.has(group) ? null : 'Z');
  }

  function result(status, conflictNets = []) {
    const nets = Object.fromEntries([...groups].map(([name, group]) =>
      [name, snapshot.get(group) ?? (patchTargets ? '미정' : 'Z')]));
    const diagnostic = {status, nets, conflictNets, reason: GATE_REASONS[status]};
    if (patchTargets) {
      const connected = new Set(connections.filter(([a, b]) => a !== b).flat());
      diagnostic.missingTargets = patchTargets.filter(name =>
        !connected.has(name) && !constants.has(root(name)) && !driven.has(root(name)));
      for (const name of diagnostic.missingTargets) nets[name] = '미연결';
    }
    return diagnostic;
  }
  function settledResult() {
    const forbidden = new Set();
    for (const [a, b] of net.complement_pairs ?? []) {
      const first = snapshot.get(groups.get(a));
      if (isLogicBit(first) && first === snapshot.get(groups.get(b))) {
        forbidden.add(a);
        forbidden.add(b);
      }
    }
    return forbidden.size ? result('forbidden', [...forbidden]) : result('ok');
  }
  const aliases = unstable => [...names].filter(name => unstable.has(groups.get(name)));
  const sameSnapshot = (a, b) => [...a].every(([name, level]) => b.get(name) === level);
  const history = [snapshot];
  for (let iter = 0; iter < maxIters; iter += 1) {
    const drivers = new Map([...snapshot.keys()].map(group => [group, new Set(constants.get(group))]));
    const dependencies = new Map();
    for (const {kind, pins, out} of gates) {
      const level = gateValue(kind, pins.map(pin => snapshot.get(pin)));
      drivers.get(out).add(level);
      if (level === null) {
        if (!dependencies.has(out)) dependencies.set(out, new Set());
        for (const pin of pins) dependencies.get(out).add(pin);
      }
    }
    const clashes = new Set();
    const resolved = new Map();
    for (const [name, values] of drivers) {
      if (values.has('0') && values.has('1')) clashes.add(name);
      let level = 'Z';
      if (!clashes.has(name)) {
        if (values.has(null)) level = null;
        else if (values.has('0')) level = '0';
        else if (values.has('1')) level = '1';
      }
      resolved.set(name, level);
    }
    if (clashes.size) {
      snapshot = resolved;
      return result('short', aliases(clashes));
    }
    if (sameSnapshot(resolved, snapshot)) {
      const unresolved = unresolvedFeedback(dependencies, snapshot);
      if (unresolved.size) return result('oscillation', aliases(unresolved));
      return settledResult();
    }
    snapshot = resolved;
    history.push(snapshot);
  }
  // A repeated snapshot identifies the cycle. Otherwise highlight the last changing pass.
  const prior = history.slice(0, -1);
  const repeated = prior.findIndex(old => sameSnapshot(old, snapshot));
  const cycle = prior.slice(repeated < 0 ? -1 : repeated);
  const unstable = new Set([...snapshot].filter(([name, level]) => cycle.some(old => old.get(name) !== level))
    .map(([name]) => name));
  if (repeated >= 0) {
    // Only uncertainty reachable from undriven inputs can be attributed to an open connection.
    const open = new Set([...snapshot.keys()].filter(name => !driven.has(name) && !constants.has(name)));
    const uncertain = gates.filter(gate => cycle.some(frame => frame.get(gate.out) === null));
    let before;
    do {
      before = open.size;
      for (const gate of uncertain) if (gate.pins.some(pin => open.has(pin))) open.add(gate.out);
    } while (open.size !== before);
    const inferred = new Map();
    for (const name of [...unstable]) {
      const readings = new Set(cycle.map(frame => frame.get(name)).filter(level => level !== null));
      if (readings.size !== 1) continue;
      if (open.has(name)) {
        snapshot.set(name, null);
        unstable.delete(name);
      } else {
        const prior = guesses.get(name), only = [...readings][0];
        if (prior?.size === 1 && prior.has(only)) inferred.set(name, only);
      }
    }
    if (open.size && unstable.size && inferred.size === unstable.size) {
      // The sole observed bits may already form a legal hold state. Check one candidate, without iteration.
      const candidate = new Map([...snapshot, ...inferred]);
      if (gates.every(({kind, pins, out}) => (candidate.get(out) !== null || open.has(out)) &&
          gateValue(kind, pins.map(pin => candidate.get(pin))) === candidate.get(out))) {
        snapshot = candidate;
        return settledResult();
      }
    }
  }
  return unstable.size ? result('oscillation', aliases(unstable)) : result('ok');
}

export function phaseForStep(step, useBonus = false) {
  return useBonus && step.phase3_variant ? {...step.phase2, ...step.phase3_variant} : step.phase2;
}

function gradeResult(status, firstMismatch = null, reason = '', highlightNets = {}) {
  return {ok: status === 'ok', status, firstMismatch, reason, highlightNets};
}

function gradeLevels(...groups) {
  return Object.fromEntries(groups.flatMap(group => Object.entries(group).map(([name, level]) => [name, String(level)])));
}

function evaluateModel(model, state, previous, inputs) {
  if (model.kind === 'rule-table') {
    const result = evalRuleTable(model.rules, state, previous, inputs);
    const rule = model.rules.find(item => item.id === result.ruleId);
    return {...result, rule, nets: gradeLevels(inputs, result.nextState)};
  }
  if (model.kind === 'boolean') {
    const outputs = Object.fromEntries(Object.entries(model.expressions).map(([name, expression]) =>
      [name, String(evalBoolean(expression, inputs))]));
    return {outputs, nextState: outputs, nets: gradeLevels(inputs, outputs), reason: ''};
  }
  const result = evalGateNet(model.net, model.wires ?? [], inputs, state);
  return {...result, outputs: result.nets, nextState: result.nets};
}

function gradeTable(phase, submission) {
  let state = phase.initial_state ?? {};
  let previous = phase.initial_inputs ?? {};
  for (const [rowIndex, row] of phase.rows.entries()) {
    const result = evaluateModel(phase.evaluator, {...state, ...row.prev}, {...previous, ...row.prev_inputs}, row.inputs);
    if (result.status === 'short' || result.status === 'oscillation') {
      return gradeResult(result.status, {rowIndex, conflictNets: result.conflictNets}, result.reason, result.nets);
    }
    for (const col of phase.editable_cols) {
      const expected = result.outputs[col];
      const answer = submission.rows?.[rowIndex];
      const value = answer && Object.hasOwn(answer, col) ? answer[col] : null;
      const got = value == null ? null : String(value);
      if (expected !== got) {
        return gradeResult('incorrect', {rowIndex, col, expected, got},
          result.reason || '이 입력에서 중간 신호와 출력 값을 확인하세요.', result.nets);
      }
    }
    state = result.nextState;
    previous = row.inputs;
  }
  return gradeResult('ok');
}

function waveFrames(phase) {
  const channels = phase.outputs ?? [{name: phase.output_name, initial_level: phase.initial_level}];
  const sharedState = Object.fromEntries(channels.map(channel => [channel.name, String(channel.initial_level)]));
  const models = channels.map(channel => {
    const model = phase.evaluators?.[channel.name] ?? phase.evaluator;
    const defaults = phase.evaluator ? sharedState : {[channel.name]: String(channel.initial_level)};
    return {
      name: channel.name, model, state: {...defaults, ...(model.initial_state ?? phase.initial_state)},
      previous: model.initial_inputs ?? phase.initial_inputs ?? {}, lastRule: null, level: String(channel.initial_level),
    };
  });
  return Array.from({length: phase.slots}, (_, slotIndex) => {
    const inputs = Object.fromEntries(phase.inputs.map(row => [row.name, row.levels[slotIndex]]));
    let markedChannel = null;
    const outputs = Object.fromEntries(models.map(channel => {
      const result = evaluateModel(channel.model, channel.state, channel.previous, inputs);
      const level = result.outputs[channel.name];
      if (level !== channel.level || (result.rule?.mark && result.ruleId !== channel.lastRule)) {
        markedChannel ??= channel.name;
      }
      Object.assign(channel, {state: result.nextState, previous: inputs, level, lastRule: result.ruleId});
      return [channel.name, {level, reason: result.reason, nets: result.nets}];
    }));
    const levels = Object.fromEntries(Object.entries(outputs).map(([name, info]) => [name, info.level]));
    return {markedChannel, nets: gradeLevels(inputs, levels), outputs};
  });
}

function waveReadings(frame, channel) {
  if (channel) return {...channel.nets, ...frame.nets};
  // An extra marker has no triggering model. Show an internal signal only if all
  // models exposing that name agree; inputs and observed outputs remain authoritative.
  const internal = new Map();
  for (const output of Object.values(frame.outputs)) {
    for (const [name, level] of Object.entries(output.nets)) {
      if (Object.hasOwn(frame.nets, name)) continue;
      if (!internal.has(name)) internal.set(name, level);
      else if (internal.get(name) !== level) internal.set(name, null);
    }
  }
  const known = Object.fromEntries([...internal].filter(([, level]) => level !== null));
  return {...known, ...frame.nets};
}

function gradeWave(phase, submission) {
  const frames = waveFrames(phase);
  const markers = new Set(Array.isArray(submission.markers) ? submission.markers : []);
  for (const [slotIndex, frame] of frames.entries()) {
    const gotMarker = markers.has(slotIndex);
    const marker = frame.markedChannel !== null;
    if (gotMarker !== marker) {
      const channel = marker ? frame.outputs[frame.markedChannel] : null;
      const reason = phase.slot_reasons?.[slotIndex] || channel?.reason ||
        (marker ? '이 시점에 유효한 전이가 있습니다.' : '이 시점에는 유효한 전이가 없습니다.');
      return gradeResult('incorrect', {slotIndex, expected: marker, got: gotMarker}, reason, waveReadings(frame, channel));
    }
    for (const [col, channel] of Object.entries(frame.outputs)) {
      const values = phase.outputs ?
        (submission.segments && Object.hasOwn(submission.segments, col) ? submission.segments[col] : null) : submission.segments;
      const value = values?.[slotIndex];
      const got = value == null ? null : String(value);
      if (channel.level !== got) {
        return gradeResult('incorrect', {slotIndex, col, expected: channel.level, got},
          phase.slot_reasons?.[slotIndex] || channel.reason || '이 구간의 출력 레벨을 확인하세요.', waveReadings(frame, channel));
      }
    }
  }
  for (const slotIndex of markers) {
    if (!Number.isInteger(slotIndex) || slotIndex < 0 || slotIndex >= frames.length) {
      return gradeResult('incorrect', {slotIndex, expected: false, got: true}, '파형 구간 안에 마커를 찍으세요.');
    }
  }
  return gradeResult('ok');
}

function gradePatch(phase, submission) {
  const wires = submission.wires ?? [];
  const {sources, targets} = phase.candidate_ports;
  if (!Array.isArray(wires) || !wires.every(wire =>
    Array.isArray(wire) && wire.length === 2 && sources.includes(wire[0]) && targets.includes(wire[1]))) {
    return gradeResult('incorrect', {wires}, '출발 단자와 도착 단자를 확인하세요.');
  }
  const requiredTargets = [...new Set((phase.expected_wires ?? []).map(([, target]) => target))];
  let firstOpen = null;
  for (const [vectorIndex, vector] of phase.testbench.entries()) {
    const result = solveGateNet(phase.net, wires, vector.inputs, vector.prev ?? {}, 8, requiredTargets);
    const {missingTargets} = result;
    if (missingTargets.length && result.status !== 'short' && result.status !== 'oscillation') {
      firstOpen ??= gradeResult('incorrect', {vectorIndex, missingTargets},
        `아직 연결되지 않은 도착 단자 ${missingTargets.join(', ')}에 선을 연결하세요. 미정은 출력값을 결정할 수 없다는 뜻입니다.`, result.nets);
      continue;
    }
    if (result.status !== 'ok') {
      const reason = result.status === 'forbidden' ? vector.fail_hint || result.reason : result.reason;
      return gradeResult(result.status, {vectorIndex, conflictNets: result.conflictNets}, reason, result.nets);
    }
    for (const [col, value] of Object.entries(vector.expected)) {
      const expected = String(value);
      const got = result.nets[col];
      if (expected !== got) {
        return gradeResult('incorrect', {vectorIndex, col, expected, got},
          vector.fail_hint || '이 입력에서 연결된 넷의 값을 확인하세요.', result.nets);
      }
    }
  }
  return firstOpen ?? gradeResult('ok');
}

function runTwinModel(model, inputs) {
  let state = model.initial_state ?? {};
  let previous = model.initial_inputs ?? {};
  return inputs.map(pins => {
    const result = evaluateModel(model, state, previous, pins);
    state = result.nextState;
    previous = pins;
    return {...result, level: result.outputs[model.output]};
  });
}

function twinNets(left, right, sharedOutput) {
  const bare = [];
  const qualified = [];
  for (const name of new Set([...Object.keys(left), ...Object.keys(right)])) {
    if (name === sharedOutput || (Object.hasOwn(left, name) && Object.hasOwn(right, name) && left[name] !== right[name])) {
      qualified.push(['A.' + name, left[name]], ['B.' + name, right[name]]);
    } else {
      bare.push([name, left[name] ?? right[name]]);
    }
  }
  return Object.fromEntries([...bare, ...qualified]);
}

function gradeTwin(phase, submission) {
  const scenarioId = submission.scenarioId ?? null;
  const scenario = phase.scenarios.find(item => item.id === scenarioId);
  if (!scenario) return gradeResult('incorrect', {scenarioId}, '두 출력이 갈라지는 경계 조건을 고르세요.');
  const left = runTwinModel(phase.modelA, scenario.inputs);
  const right = runTwinModel(phase.modelB, scenario.inputs);
  const diffIndex = left.findIndex(({level}, index) => level !== right[index].level);
  const sample = diffIndex === -1 ? left.length - 1 : diffIndex;
  const sharedOutput = phase.modelA.output === phase.modelB.output ? phase.modelA.output : null;
  const nets = twinNets(left[sample].nets, right[sample].nets, sharedOutput);
  if (diffIndex === -1) {
    return gradeResult('incorrect', {scenarioId, slotIndex: sample, expected: true, got: false},
      scenario.hint || '이 조건에서 두 출력이 같습니다.', nets);
  }
  const expectedChain = phase.expected_chain ?? phase.chain_slots.map(slot => slot.answer);
  for (const [chainIndex, expected] of expectedChain.entries()) {
    const got = submission.chain?.[chainIndex] ?? null;
    if (expected !== got) {
      return gradeResult('incorrect', {scenarioId, chainIndex, expected, got},
        scenario.hint || '이 조건에서 원인과 출력의 순서를 확인하세요.', nets);
    }
  }
  return gradeResult('ok');
}

export function gradeStep(step, submission, useBonus = false) {
  const phase = phaseForStep(step, useBonus);
  const answer = submission ?? {};
  switch (step.template) {
    case 'table-trace': return gradeTable(phase, answer);
    case 'wave-draw': return gradeWave(phase, answer);
    case 'block-patch': return gradePatch(phase, answer);
    case 'twin-diff': return gradeTwin(phase, answer);
    default: throw new Error('등록되지 않은 작업대 형식입니다.');
  }
}
