const tag = 'sqlite-lab-window-frames';
const revision = 'sqlite.window-frames@9432f2e4c6c167234b25aa0c07afd8f5929fae953ae08f5eef10b8ab54c11a52';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  const WindowFrames = class extends HTMLElement {
    #listeners;

    constructor() {
      super();
      this.attachShadow({ mode: 'open' });
    }

    connectedCallback() {
      if (this.#listeners) return;
      this.#listeners = new AbortController();
      const options = { signal: this.#listeners.signal };
      const root = this.shadowRoot;
      const rows = [[1, 1, 1], [2, 1, 2], [3, 2, 3]];
      const slotY = id => 60 + (id - 1) * 52;
      const choices = `<option value="" disabled selected>Choose ids</option>${rows.map(([id]) =>
        `<option value="${id}">${rows.slice(0, id).map(([i]) => i).join(', ')}</option>`).join('')}`;
      let current = 1;
      let revealed = false;

      root.innerHTML = `
        <style>
          :host { display: block; color: #132e46; font: 16px/1.45 system-ui, sans-serif; }
          *, *::before, *::after { box-sizing: border-box; }
          [hidden] { display: none !important; }
          section { padding: 12px; background: #f7fafc; border: 1px solid #425b70; border-radius: 12px; }
          h3, p { margin: 0 0 8px; }
          h3 { font-size: 1.25rem; line-height: 1.2; }
          .cue { color: #425b70; font-size: .875rem; }
          .predictions, .buttons { display: flex; flex-wrap: wrap; gap: 8px; margin-block: 10px; }
          .predictions label { flex: 1 1 200px; }
          select, button { display: block; min-width: 44px; min-height: 44px; padding: 6px 10px;
            font: inherit; color: #132e46; background: white; border: 1px solid #425b70; border-radius: 6px; }
          select { width: 100%; margin-block-start: 6px; }
          button { cursor: pointer; }
          button:disabled { color: #425b70; background: #edf2f6; cursor: default; }
          :focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
          .diagram { display: block; width: 100%; max-width: 316px; height: auto; margin: 8px auto; }
          svg text { fill: #132e46; font-size: 15px; }
          svg .data, code { font-family: ui-monospace, monospace; }
          svg .title, svg .sum { font-weight: 700; }
          svg .sum { font-size: 18px; }
          .slot { cursor: pointer; }
          .slot rect { fill: white; stroke: #425b70; }
          .slot text { pointer-events: none; }
          .slot .pointer { display: none; fill: #132e46; }
          .slot.current rect { fill: #d8f3ed; stroke: #00685e; stroke-width: 2.5; }
          .slot.current .pointer { display: block; }
          .rows { fill: #d8f3ed; stroke: #00685e; }
          .range { fill: #e2efff; stroke: #175797; stroke-dasharray: 5 3; }
          .link { fill: none; stroke: #132e46; stroke-width: 1.5; }
          .peers { pointer-events: none; }
          .peer { fill: none; stroke: #132e46; stroke-width: 2; }
          .results { margin-top: 10px; }
          table { width: 100%; max-width: 400px; border-collapse: collapse; margin-block: 10px; }
          caption { text-align: left; color: #425b70; }
          th, td { padding: 4px; text-align: center; border-bottom: 1px solid #9aafbf; }
          th code { font-size: .875em; }
          th small { display: block; }
          .sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
            overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
        </style>
        <section aria-label="Which ids contribute to each window sum?">
          <p class="cue">028 / 01 · Window frames</p>
          <h3>Which ids contribute to each window sum?</h3>
          <label>Current row
            <select class="current-id" autocomplete="off">${rows.map(([id]) =>
              `<option value="${id}">id ${id}</option>`).join('')}</select>
          </label>
          <svg class="diagram" viewBox="0 0 272 258" aria-hidden="true">
            <rect width="272" height="258" rx="10" fill="#f7fafc"/>
            <g text-anchor="middle">
              <text x="37" y="18" class="title">ROWS</text>
              <text x="37" y="39">by <tspan class="data">id</tspan></text>
              <text x="235" y="18" class="title">RANGE</text>
              <text x="235" y="39">by <tspan class="data">k</tspan></text>
              <text y="43" class="data"><tspan x="103">id</tspan><tspan x="136">k</tspan><tspan x="169">v</tspan></text>
              <g class="frames"></g>
              ${rows.map(([id, k, v]) => {
                const y = slotY(id);
                return `<g class="slot" data-id="${id}">
                  <rect x="78" y="${y}" width="116" height="48" rx="6"/>
                  <path class="pointer" d="M83 ${y + 19}l7 5 -7 5Z"/>
                  <text y="${y + 29}" class="data"><tspan x="103">${id}</tspan><tspan x="136">${k}</tspan><tspan x="169">${v}</tspan></text>
                </g>`;
              }).join('')}
              <g class="peers"></g>
            </g>
          </svg>
          <p>The input rows <code>(id, k, v)</code> are ${rows.map(row => `<code>(${row.join(', ')})</code>`).join(', ')}.</p>
          <p class="state"></p>
          <div class="predictions">
            <label>Contributing ids for ROWS by <code>id</code><select class="predict-rows" autocomplete="off">${choices}</select></label>
            <label>Contributing ids for RANGE by <code>k</code><select class="predict-range" autocomplete="off">${choices}</select></label>
          </div>
          <div class="buttons">
            <button type="button" class="reveal" disabled>Reveal</button>
            <button type="button" class="reset">Reset</button>
          </div>
          <div class="results" hidden></div>
          <p class="sr" role="status" aria-live="polite" aria-atomic="true"></p>
        </section>`;

      const find = selector => root.querySelector(selector);
      const rowControl = find('.current-id');
      const predictions = [find('.predict-rows'), find('.predict-range')];
      const reveal = find('.reveal');
      const state = find('.state');
      const frames = find('.frames');
      const peers = find('.peers');
      const results = find('.results');
      const live = find('[role="status"]');
      const slots = root.querySelectorAll('.slot');

      function start(id, message = '') {
        current = id;
        revealed = false;
        rowControl.value = String(id);
        predictions.forEach(select => { select.value = ''; });
        reveal.disabled = true;
        results.hidden = true;
        results.replaceChildren();
        frames.replaceChildren();
        peers.replaceChildren();
        slots.forEach(slot => slot.classList.toggle('current', Number(slot.dataset.id) === id));
        state.textContent = `Current id ${id}. Choose which ids contribute to each sum.`;
        live.textContent = message;
      }

      function drawFrame(members, isRows) {
        const mid = isRows ? 37 : 235;
        const edge = isRows ? 65 : 207;
        const rowEdge = isRows ? 78 : 194;
        const bottom = slotY(members.at(-1)[0]) + 49;
        const sum = members.reduce((total, [, , v]) => total + v, 0);
        return `<rect class="${isRows ? 'rows' : 'range'}" x="${mid - 28}" y="57" width="56" height="${bottom - 57}" rx="6"/>
          ${members.map(([id, , v]) => {
            const y = slotY(id) + 24;
            return `<path class="link" d="M${rowEdge} ${y}H${edge}"/>
              <text x="${mid}" y="${y + 5}" class="data">${v}</text>`;
          }).join('')}
          <path class="link" d="M${mid} ${bottom}V229m-4 -5 4 5 4 -5"/>
          <text x="${mid}" y="249" class="sum data">Σ ${sum}</text>`;
      }

      function explain(announce) {
        const k = rows[current - 1][1];
        const byId = rows.slice(0, current);
        const byK = rows.filter(([, key]) => key <= k);
        const matched = [byId, byK].map((members, i) => Number(predictions[i].value) === members.length);
        const equation = members => {
          const values = members.map(([, , v]) => v);
          return values.length === 1 ? `gives ${values[0]}` :
            `gives ${values.join(' + ')} = ${values.reduce((a, b) => a + b, 0)}`;
        };
        const ids = members => `${members.length === 1 ? 'id' : 'ids'} ${members.map(([id]) => id).join(', ')}`;
        const reason = k === 1 ? 'Ids 1 and 2 are peers at k = 1, so both enter the RANGE frame together.' :
          'Ids 1 and 2 are earlier at k = 1, and id 3 enters at k = 2.';
        state.textContent = `Current id ${current}. The solid ROWS frame follows id position. The dashed RANGE frame follows k.`;
        results.innerHTML = `
          <p class="feedback"></p>
          <p>The ROWS frame stops at id ${current} in its <code>ORDER BY id</code>. It includes ${ids(byId)} and ${equation(byId)}.</p>
          <p>${reason} RANGE includes ${ids(byK)} and ${equation(byK)}.</p>
          <p>The frame paths explain the recorded sums. Both the ordering and the frame type change between these two windows.</p>
          <table>
            <caption>Recorded ranking results in final display order (<code>ORDER BY id</code>)</caption>
            <thead><tr><th scope="col">id</th><th scope="col"><code>rank()</code><small>by k</small></th>
              <th scope="col"><code>row_number()</code><small>by k, id</small></th></tr></thead>
            <tbody><tr><th scope="row">1</th><td>1</td><td>1</td></tr>
              <tr><th scope="row">2</th><td>1</td><td>2</td></tr>
              <tr><th scope="row">3</th><td>3</td><td>3</td></tr></tbody>
          </table>
          <p>Rank ties on k. Two rows precede k = 2, so its rank is 3. Row number breaks the k tie with id. The final <code>ORDER BY id</code> only controls display.</p>`;
        const feedback = `ROWS ${matched[0] ? 'matches' : 'needs correction'}. RANGE ${matched[1] ? 'matches' : 'needs correction'}.`;
        find('.feedback').textContent = feedback + (matched.every(Boolean) ? '' : ' You can revise either prediction.');
        if (announce) live.textContent = `Id ${current} revealed. ${feedback} ROWS ${equation(byId)}. RANGE ${equation(byK)}.`;
        else live.textContent = feedback;
      }

      rowControl.addEventListener('change', () => {
        const id = Number(rowControl.value);
        if (id !== current) start(id, `Current id ${id}. Choose both predictions.`);
      }, options);
      find('.diagram').addEventListener('click', event => {
        const slot = event.target.closest('.slot');
        if (!slot) return;
        const id = Number(slot.dataset.id);
        if (id !== current) start(id, `Current id ${id}. Choose both predictions.`);
        rowControl.focus();
      }, options);
      predictions.forEach(select => select.addEventListener('change', () => {
        if (revealed) explain(false);
        else {
          const [rowsGuess, rangeGuess] = predictions.map(input => input.value);
          reveal.disabled = !(rowsGuess && rangeGuess);
          let message = 'Predictions set. Reveal is ready.';
          if (!rowsGuess && !rangeGuess) message = 'Choose both predictions.';
          else if (!rowsGuess) message = 'Choose a ROWS prediction.';
          else if (!rangeGuess) message = 'Choose a RANGE prediction.';
          if (live.textContent !== message) live.textContent = message;
        }
      }, options));
      reveal.addEventListener('click', () => {
        if (revealed || !predictions.every(select => select.value)) return;
        revealed = true;
        const k = rows[current - 1][1];
        frames.innerHTML = drawFrame(rows.slice(0, current), true) +
          drawFrame(rows.filter(([, key]) => key <= k), false);
        peers.innerHTML = `<circle class="peer" cx="136" cy="84" r="12"/>
          <circle class="peer" cx="136" cy="136" r="12"/>
          <text x="136" y="18">k=1 peers</text>`;
        explain(true);
        results.hidden = false;
        if (root.activeElement === reveal) predictions[1].focus();
        reveal.disabled = true;
      }, options);
      find('.reset').addEventListener('click', () => start(1, 'Reset to id 1. Choose both predictions.'), options);
      start(1);
    }

    disconnectedCallback() {
      this.#listeners?.abort();
      this.#listeners = undefined;
      this.shadowRoot.replaceChildren();
    }
  };
  Object.defineProperty(WindowFrames, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, WindowFrames);
}
