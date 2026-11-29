export function setupPanels() {
  const layout = document.querySelector('.layout');
  const scrim = document.querySelector('.scrim');
  const desktop = matchMedia('(min-width: 1024px)');
  const widthKey = 'interactive-panel-w';
  const docked = { left: true, right: true };
  const sides = ['left', 'right'];
  const panels = {};
  const background = new Set();
  let drawer = null;
  let opener = null;
  let drag = null;

  function readWidths() {
    try {
      const value = JSON.parse(localStorage.getItem(widthKey));
      if (value && typeof value === 'object' && !Array.isArray(value)) return value;
    } catch {} // Local files can run with storage blocked.
    return {};
  }

  const saved = readWidths();
  for (const side of sides) {
    const left = side === 'left';
    const el = layout.querySelector('.panel-' + side);
    const min = left ? 220 : 280;
    const max = left ? 480 : 720;
    const value = saved[side];
    const toggles = document.querySelectorAll(`button[aria-controls="${el.id}"][aria-expanded]`);
    panels[side] = {
      el, min, max, toggles, handle: el.querySelector('.panel-resize'),
      toggle: document.getElementById('toggle-' + side), property: left ? '--pl-user' : '--pr-user',
      preferred: Number.isFinite(value) && value >= min && value <= max ? value : null,
    };
  }

  function saveWidth(side) {
    const values = readWidths();
    const value = panels[side].preferred;
    if (value === null) delete values[side];
    else values[side] = value;
    try { localStorage.setItem(widthKey, JSON.stringify(values)); } catch {}
  }

  function fitWidths(first = 'left') {
    if (!desktop.matches) return;
    const width = layout.clientWidth;
    // Defaults mirror the responsive CSS. Preserve preferred widths across viewport changes.
    const defaults = {
      left: Math.max(260, Math.min(320, window.innerWidth * .20)),
      right: Math.max(320, Math.min(400, window.innerWidth * .24)),
    };
    const other = first === 'left' ? 'right' : 'left';
    const desired = {};
    for (const side of sides) desired[side] = panels[side].preferred ?? defaults[side];
    let excess = sides.reduce((sum, side) => sum + (docked[side] ? desired[side] : 0), 400 - width);
    for (const side of [first, other]) {
      if (!docked[side] || excess <= 0) continue;
      const shrink = Math.min(excess, desired[side] - panels[side].min);
      desired[side] -= shrink;
      excess -= shrink;
    }
    for (const side of sides) {
      const panel = panels[side];
      const opposite = side === 'left' ? 'right' : 'left';
      const limit = width - 400 - (docked[opposite] ? desired[opposite] : 0);
      panel.limit = Math.max(panel.min, Math.min(panel.max, Math.floor(limit)));
      panel.width = desired[side];
      if (panel.preferred !== null || desired[side] < defaults[side]) {
        layout.style.setProperty(panel.property, desired[side] + 'px');
      } else {
        layout.style.removeProperty(panel.property);
      }
      panel.handle.setAttribute('aria-valuemin', panel.min);
      panel.handle.setAttribute('aria-valuemax', panel.limit);
      panel.handle.setAttribute('aria-valuenow', Math.min(panel.limit, Math.round(panel.width)));
    }
  }

  function setWidth(side, px) {
    const panel = panels[side];
    panel.preferred = px === null ? null : Math.min(panel.limit, Math.max(panel.min, Math.round(px)));
    fitWidths(side);
  }

  function updatePanels() {
    for (const el of background) el.inert = false;
    background.clear();
    for (const side of sides) {
      const panel = panels[side];
      const expanded = desktop.matches ? docked[side] : drawer === side;
      panel.el.classList.toggle('is-open', expanded);
      panel.el.inert = !expanded;
      for (const toggle of panel.toggles) toggle.setAttribute('aria-expanded', String(expanded));
      if (drawer === side) {
        panel.el.setAttribute('role', 'dialog');
        panel.el.setAttribute('aria-modal', 'true');
      } else {
        panel.el.removeAttribute('role');
        panel.el.removeAttribute('aria-modal');
      }
    }
    scrim.classList.toggle('is-on', !!drawer);
    if (drawer) {
      // Inert every background branch while keeping the active drawer and scrim usable.
      function lockSiblings(parent) {
        for (const el of parent.children) {
          if (el === panels[drawer].el || el === scrim || el.inert) continue;
          if (el.contains(panels[drawer].el) || el.contains(scrim)) lockSiblings(el);
          else {
            el.inert = true;
            background.add(el);
          }
        }
      }
      lockSiblings(document.body);
    }
  }

  const focusSelector = 'a[href],button,input,select,textarea,[tabindex]';
  function focusTargets() {
    const visible = [...panels[drawer].el.querySelectorAll(focusSelector)].filter(el =>
      el.tabIndex >= 0 && !el.matches(':disabled') && !el.closest('[inert]') && el.getClientRects().length);
    return visible.filter(el => {
      if (!el.matches('input[type="radio"][name]')) return true;
      const group = visible.filter(target => sameRadioGroup(el, target));
      return el === (group.find(radio => radio.checked) ?? group[0]);
    });
  }

  function sameRadioGroup(first, second) {
    return first.matches('input[type="radio"][name]') && second.matches('input[type="radio"][name]') &&
      first.name === second.name && first.form === second.form;
  }

  function open(side, focusTarget = null) {
    if (desktop.matches) {
      docked[side] = true;
      fitWidths(side);
    } else {
      if (!drawer) opener = document.activeElement === document.body ? null : document.activeElement;
      drawer = side;
    }
    updatePanels();
    if (focusTarget) focusTarget.focus();
    else if (drawer) focusTargets()[0]?.focus({ preventScroll: true });
  }

  function close(focusTarget = null) {
    if (!drawer) {
      focusTarget?.focus();
      return;
    }
    const fallback = panels[drawer].toggle;
    drawer = null;
    updatePanels();
    const canRestore = opener?.isConnected && !opener.closest('[inert]') && opener.getClientRects().length;
    const target = focusTarget ?? (canRestore ? opener : fallback);
    target.focus({ preventScroll: !focusTarget });
    opener = null;
  }

  function finishDrag() {
    if (!drag) return;
    const { side, id } = drag;
    drag = null;
    const handle = panels[side].handle;
    if (handle.hasPointerCapture(id)) handle.releasePointerCapture(id);
    layout.classList.remove('is-resizing');
    saveWidth(side);
  }

  for (const side of sides) {
    const { toggle, handle } = panels[side];
    const direction = side === 'left' ? 1 : -1;
    toggle.addEventListener('click', () => {
      if (desktop.matches && docked[side]) {
        docked[side] = false;
        updatePanels();
        fitWidths();
      } else if (drawer === side) close();
      else open(side);
    });
    handle.addEventListener('keydown', event => {
      if (!desktop.matches || !['Home', 'ArrowRight', 'ArrowLeft'].includes(event.key)) return;
      event.preventDefault();
      event.stopPropagation();
      const step = (event.shiftKey ? 64 : 16) * direction;
      const delta = event.key === 'ArrowRight' ? step : -step;
      setWidth(side, event.key === 'Home' ? null : panels[side].width + delta);
      saveWidth(side);
    });
    handle.addEventListener('dblclick', () => {
      if (desktop.matches) {
        setWidth(side, null);
        saveWidth(side);
      }
    });
    handle.addEventListener('pointerdown', event => {
      if (!desktop.matches || drag || !event.isPrimary || event.button !== 0) return;
      event.preventDefault();
      handle.setPointerCapture(event.pointerId);
      drag = { side, id: event.pointerId, x: event.clientX, width: panels[side].width };
      layout.classList.add('is-resizing');
    });
    handle.addEventListener('pointermove', event => {
      if (drag?.side === side && drag.id === event.pointerId) {
        setWidth(side, drag.width + direction * (event.clientX - drag.x));
      }
    });
    for (const name of ['pointerup', 'pointercancel', 'lostpointercapture']) {
      handle.addEventListener(name, event => {
        if (drag?.side === side && drag.id === event.pointerId) finishDrag();
      });
    }
  }

  for (const button of document.querySelectorAll('[data-close-panel]')) {
    button.addEventListener('click', () => close());
  }
  document.addEventListener('keydown', event => {
    if (!drawer) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      close();
    } else if (event.key === 'Tab') {
      const targets = focusTargets();
      const first = targets[0], last = targets.at(-1);
      const next = event.shiftKey ? last : first;
      const active = document.activeElement;
      const current = targets.find(target => target === active || sameRadioGroup(active, target));
      if (!current || current === (event.shiftKey ? first : last)) {
        event.preventDefault();
        next?.focus();
      }
    }
  });
  desktop.addEventListener('change', () => {
    finishDrag();
    const focusedSide = sides.find(side => panels[side].el.contains(document.activeElement));
    if (drawer) close();
    else updatePanels();
    if (focusedSide && panels[focusedSide].el.inert) panels[focusedSide].toggle.focus();
    fitWidths();
  });
  window.addEventListener('resize', () => fitWidths());
  updatePanels();
  fitWidths();
  return { open, close };
}
