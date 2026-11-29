// Schema text is authored content, including labels and signal names.
export function escapeMarkup(value) {
  return String(value ?? '').replace(/[&<>"']/g, ch => (
    {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]
  ));
}

function diagramLayout(diagram) {
  const ports = new Map();
  const number = (value, fallback) => Number.isFinite(value) ? value : fallback;
  const nodes = diagram.nodes.map((node, index) => {
    const sides = {left: [], right: [], top: [], bottom: []};
    for (const p of node.ports ?? []) sides[p.side ?? 'left'].push(p);
    const w = number(node.width ?? node.w, Math.max(128, 48 * Math.max(sides.top.length, sides.bottom.length)));
    const h = number(node.height ?? node.h, Math.max(82, 48 * Math.max(sides.left.length, sides.right.length)));
    const x = number(node.x, 60 + index * 235), y = number(node.y, 66);
    for (const [side, entries] of Object.entries(sides)) {
      entries.forEach((p, i) => {
        const fraction = (i + 0.5) / entries.length;
        const dx = Number(side === 'right') - Number(side === 'left');
        const dy = Number(side === 'bottom') - Number(side === 'top');
        const bx = x + w * (dx === 0 ? fraction : Number(dx > 0));
        const by = y + h * (dy === 0 ? fraction : Number(dy > 0));
        const invertingOutput = side === 'right' && ['NAND', 'NOR', 'NOT'].includes(String(node.kind).toUpperCase());
        ports.set(p.id, {...p, active_low: p.active_low ?? invertingOutput, dx, dy, bx, by, x: bx + dx * 35, y: by + dy * 35});
      });
    }
    return {...node, x, y, w, h};
  });
  return {nodes, ports};
}

const svgText = (x, y, value, cls = '', anchor = 'middle') =>
  `<text x="${x}" y="${y}" class="${cls}" text-anchor="${anchor}" dominant-baseline="central">${escapeMarkup(value)}</text>`;
const svgPath = (d, cls = 'signal') => `<path class="${cls}" d="${escapeMarkup(d)}"/>`;
const hitRect = (x, y, w = 46, h = 46) =>
  `<rect class="hit-region" x="${x}" y="${y}" width="${w}" height="${h}" rx="6"/>`;

export function renderDiagramSvg(diagram, {clues = true} = {}) {
  const {nodes, ports} = diagramLayout(diagram);
  const cues = clues ? diagram.cues ?? [] : [];
  const usedCues = new Set();
  const attrs = (ids, label, cue = cues.find(c => ids.includes(c.target) && !usedCues.has(c.id))) => {
    if (!clues) return '';
    if (cue) usedCues.add(cue.id);
    const name = escapeMarkup(cue?.label ?? label);
    return ` data-part="${escapeMarkup(label)}" role="button" tabindex="0" aria-label="${name}"` +
      (cue ? ` data-cue-id="${escapeMarkup(cue.id)}" aria-pressed="false"` : '');
  };

  const block = node => {
    const {x, y, w, h} = node;
    const kind = String(node.kind ?? '').toUpperCase();
    // IEC rectangular logic symbols retain the authored port positions on all four sides.
    const symbol = {AND: '&', NAND: '&', OR: '≥1', NOR: '≥1', XOR: '=1', NOT: '1', BUF: '1'}[kind];
    const title = node.label ?? node.id;
    return `<g data-node="${escapeMarkup(node.id)}"${attrs([node.id], title)}>
      ${clues ? hitRect(x - Math.max(0, 46 - w) / 2, y - Math.max(0, 46 - h) / 2, Math.max(w, 46), Math.max(h, 46)) : ''}
      <rect class="logic-block" x="${x}" y="${y}" width="${w}" height="${h}" rx="4"/>
      ${symbol ? svgText(x + w / 2, y + h / 2 - 10, symbol, 'logic-symbol') : ''}
      ${svgText(x + w / 2, y + h / 2 + (symbol ? 15 : 0), title, 'block-name')}
    </g>`;
  };

  const pin = p => {
    const {x, y, bx, by, dx, dy} = p;
    const bubble = p.active_low || p.edge === 'falling';
    const name = p.label ?? p.id;
    const pinText = dx ? svgText((x + bx) / 2, y - 13, name, 'pin-name') :
      svgText(x + 11, (y + by) / 2, name, 'pin-name', 'start');
    return `<g data-port="${escapeMarkup(p.id)}" data-net="${escapeMarkup(p.net ?? p.id)}" data-x="${x}" data-y="${y}"${attrs([p.id], name)}>
      ${hitRect(x - 23, y - 23)}
      ${svgPath(`M ${x} ${y} L ${bx + (bubble ? dx * 9 : 0)} ${by + (bubble ? dy * 9 : 0)}`)}
      ${bubble ? `<circle class="bubble" cx="${bx + dx * 5}" cy="${by + dy * 5}" r="4.5"/>` : ''}
      ${p.edge ? svgPath(`M ${bx - dy * 7} ${by + dx * 7} l ${-dx * 10 + dy * 7} ${-dy * 10 - dx * 7} L ${bx + dy * 7} ${by - dx * 7}`) : ''}
      <circle class="terminal" cx="${x}" cy="${y}" r="3.5"/>${pinText}
    </g>`;
  };

  const wire = item => {
    const point = value => {
      const p = typeof value === 'string' ? ports.get(value) : value;
      if (Array.isArray(p)) return p;
      return p && [p.x, p.y];
    };
    const start = point(item.from), end = point(item.to);
    const points = item.points?.map(point) ?? (start && end ?
      [start, [(start[0] + end[0]) / 2, start[1]], [(start[0] + end[0]) / 2, end[1]], end] : []);
    const d = item.d ?? (points.length ? 'M' + points.map(pair => pair.join(' ')).join(' L') : '');
    const net = item.net ?? item.id;
    // Place a separate 46px hit area at the midpoint of the rendered path, including authored Béziers.
    return `<g data-net="${escapeMarkup(net)}">${svgPath(d)}
      ${clues && d ? `<g class="wire-target"${attrs([item.id, item.net].filter(Boolean), net)}>
        ${hitRect(-23, -23)}</g>` : ''}</g>`;
  };

  const minX = Math.min(0, ...nodes.map(n => n.x - 60));
  const minY = Math.min(0, ...nodes.map(n => n.y - 60));
  const width = Math.max(110, diagram.width ?? 300, ...nodes.map(n => n.x + n.w + 65)) - minX;
  const height = Math.max(diagram.height ?? (nodes.length ? 185 : 10), ...nodes.map(n => n.y + n.h + 60));
  const wires = diagram.wires.map(wire).join('');
  const blocks = nodes.map(block).join('');
  const pins = [...ports.values()].map(pin).join('');
  const fallback = cues.filter(c => !usedCues.has(c.id));
  const fallbackRows = fallback.map((c, i) => {
    const y = height + i * 54;
    return `<g${attrs([], c.label, c)}><rect class="fallback-cue" x="${minX + 16}" y="${y}" width="${width - 32}" height="46" rx="5"/>
      ${svgText(minX + width / 2, y + 23, c.label, 'pin-name')}</g>`;
  });
  const fullHeight = height - minY + fallback.length * 54;
  return `<svg class="logic-diagram" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="논리 회로"
    width="${width}" height="${fullHeight}" viewBox="${minX} ${minY} ${width} ${fullHeight}">
    <g class="fixed-wires">${wires}</g><g class="patch-wires"></g>
    ${blocks}${pins}${fallbackRows.join('')}
  </svg>`;
}

export function layoutDiagramSvg(svgEl) {
  for (const target of svgEl.querySelectorAll('.wire-target')) {
    const path = target.previousElementSibling;
    const svg = svgEl.viewBox.baseVal;
    let p = {x: svg.x + 25, y: svg.y + 25};
    if (path.getTotalLength() > 0) p = path.getPointAtLength(path.getTotalLength() / 2);
    target.setAttribute('transform', `translate(${p.x} ${p.y})`);
    path.addEventListener('click', () => target.dispatchEvent(new MouseEvent('click', {bubbles: true})));
  }
  // Browser geometry includes curves, direction changes and the hit area around each wire.
  // Expand both the coordinate space and the physical surface; a narrower tray can then scroll it.
  const bounds = svgEl.getBBox();
  if (bounds.width || bounds.height) {
    const view = svgEl.viewBox.baseVal;
    const x = Math.min(view.x, Math.floor(bounds.x - 3));
    const y = Math.min(view.y, Math.floor(bounds.y - 3));
    const width = Math.max(view.x + view.width, Math.ceil(bounds.x + bounds.width + 3)) - x;
    const height = Math.max(view.y + view.height, Math.ceil(bounds.y + bounds.height + 3)) - y;
    svgEl.setAttribute('viewBox', `${x} ${y} ${width} ${height}`);
    svgEl.setAttribute('width', width);
    svgEl.setAttribute('height', height);
  }
}

export function drawPatchWires(svg, wires, ports) {
  const blocks = [...svg.querySelectorAll('.logic-block')].map(rect => rect.getBBox());
  const view = svg.viewBox.baseVal;
  function route(a, b, lane) {
    const x = Number(a.dataset.x), y = Number(a.dataset.y);
    const u = Number(b.dataset.x), v = Number(b.dataset.y);
    const middleX = (x + u) / 2, middleY = (y + v) / 2;
    const inset = 8 + (lane % 4) * 4;
    const vertical = column => [[x, y], [column, y], [column, v], [u, v]];
    const horizontal = row => [[x, y], [x, row], [u, row], [u, v]];
    const candidates = [[[x, y], [u, v]], vertical(middleX), horizontal(middleY),
      horizontal(view.y + inset), horizontal(view.y + view.height - inset),
      vertical(view.x + inset), vertical(view.x + view.width - inset)];
    const score = points => {
      let crossings = 0, length = 0;
      for (let i = 1; i < points.length; i++) {
        const [x0, y0] = points[i - 1], [x1, y1] = points[i];
        length += Math.hypot(x1 - x0, y1 - y0);
        crossings += blocks.filter(rect =>
          Math.min(x0, x1) < rect.x + rect.width && Math.max(x0, x1) > rect.x
          && Math.min(y0, y1) < rect.y + rect.height && Math.max(y0, y1) > rect.y).length;
      }
      return [crossings, length];
    };
    // A direct jumper makes crossed feedback legible. Detour if a block is in the way.
    const ranked = candidates.map(points => ({points, cost: score(points)}))
      .sort((a, b) => a.cost[0] - b.cost[0] || a.cost[1] - b.cost[1]);
    return ranked[0].points.map(([px, py], i) => `${i ? 'L' : 'M'} ${px} ${py}`).join(' ');
  }
  svg.querySelector('.patch-wires').innerHTML = wires.map(([source, target], i) =>
    `<g data-net="${escapeMarkup(target)}"><title>${escapeMarkup(source)} → ${escapeMarkup(target)}</title>
    ${svgPath(route(ports.get(source), ports.get(target), i))}</g>`).join('');
}

export function applyNetHighlights(svgEl, highlightNets = {}, conflicts = [], status = '') {
  if (!svgEl) return;
  const affected = new Set(conflicts);
  for (const el of svgEl.querySelectorAll('[data-net]')) {
    const name = el.dataset.net;
    if (Object.hasOwn(highlightNets, name)) el.dataset.level = highlightNets[name];
    else delete el.dataset.level;
    if (affected.has(name)) {
      el.dataset.conflict = status;
      if (status === 'short') el.dataset.level = 'SHORT';
    } else delete el.dataset.conflict;
  }
}
