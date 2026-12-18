const tag = 'sqlite-lab-join-loops';
const revision = 'sqlite.join-loops@7b5f775b420373ab955282623b685daa2195332e5921f11a8f1c17dd71969371';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  const JoinLoops = class extends HTMLElement {
    #listeners;

    constructor() {
      super();
      this.attachShadow({ mode: 'open' });
    }

    connectedCallback() {
      if (this.#listeners) return;
      this.#listeners = new AbortController();
      const { signal } = this.#listeners;
      const root = this.shadowRoot;
      // Lesson 033/02 uses the fixture on one connection and adds ids 4 and 5 together.
      const rows = [
        { id: 1, x: 1, y: 2 }, { id: 2, x: 2, y: 1 }, { id: 3, x: 4, y: 5 },
        { id: 4, x: 1, y: 2 }, { id: 5, x: 1, y: 2 },
      ];
      const ordered = [[1, 2], [2, 1], [2, 4], [2, 5], [4, 2], [5, 2]];
      const explored = new Set();
      let revealed = false;
      const pair = (a, b) => `(${a},${b})`;
      const candidateText = rows.map(({ id, x }) => `<code>${id} → ${x}</code>`).join(', ');

      root.innerHTML = `
        <style>
          :host { display:block; min-inline-size:0; color:#132e46; font:1rem/1.45 system-ui,sans-serif; }
          *, *::before, *::after { box-sizing:border-box; }
          section { padding:12px; border:1px solid #425b70; border-radius:12px; background:#f7fafc; }
          h3, h4, p { margin:0 0 .5em; }
          .cue { font-size:.875rem; color:#425b70; }
          code { font-family:ui-monospace,monospace; }
          .controls { display:flex; flex-wrap:wrap; align-items:end; gap:8px; margin-block:12px; }
          label { flex:1 1 12rem; min-inline-size:0; font-weight:600; }
          select, button {
            min-inline-size:44px; min-block-size:44px; border:1px solid #425b70; border-radius:6px;
            padding:5px 10px; background:white; color:#132e46; font:inherit;
          }
          select { display:block; inline-size:100%; margin-block-start:4px; }
          button:enabled, [data-row] { cursor:pointer; }
          button:disabled { background:#e7eef4; color:#425b70; }
          :focus-visible { outline:3px solid #175797; outline-offset:2px; }
          .buttons { display:flex; flex-wrap:wrap; gap:8px; }
          [data-feedback] { font-weight:700; }
          .explore { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,252px),1fr)); gap:12px; align-items:start; }
          svg { display:block; inline-size:100%; max-inline-size:320px; height:auto; margin-inline:auto; }
          svg text { fill:#132e46; font:15px ui-monospace,monospace; }
          svg .slot rect, svg .candidate { fill:#fff; stroke:#425b70; }
          svg .slot.selected rect, svg .outer { fill:#e2efff; stroke:#175797; stroke-width:2; }
          svg .slot.selected text, svg .key { font-weight:700; }
          svg .keyline { stroke:#175797; stroke-width:2; }
          svg .matched { fill:#d8f3ed; stroke:#00685e; stroke-width:2; }
          svg .link { fill:none; stroke:#00685e; stroke-width:2; }
          svg .tip { fill:#00685e; }
          svg .stop { fill:none; stroke:#963619; stroke-width:2; }
          svg .empty { fill:#ffebdf; stroke:#963619; stroke-dasharray:4 3; }
          .answers { margin-block-start:12px; padding:10px; background:white; border:1px solid #425b70; border-radius:8px; }
          .pairs { display:flex; flex-wrap:wrap; gap:5px; list-style:none; padding:0; margin:0 0 .6em; }
          .pairs li { padding:2px 5px; border:1px solid #425b70; border-radius:4px; }
          .pairs .current { outline:1px solid #00685e; outline-offset:-4px; background:#d8f3ed; font-weight:700; }
          .sr-only { position:absolute; inline-size:1px; block-size:1px; padding:0; overflow:hidden; clip-path:inset(50%); white-space:nowrap; }
        </style>
        <section aria-label="Join loops. How many inner rows match?">
          <p class="cue">Lesson 033 / 02</p>
          <h3>One outer row at a time</h3>
          <p>How many inner rows have a <code>b.x</code> equal to the chosen <code>a.y</code>?</p>
          <p>Use the starting rows plus ids 4 and 5 from the single INSERT. Choose an outer id here or in the drawing.</p>
          <div class="controls">
            <label>Outer row (a.id)
              <select data-outer>${rows.map(({ id }) => `<option value="${id}">${id}</option>`).join('')}</select>
            </label>
            <label>Predicted match count
              <select data-guess>
                <option value="">Choose a count</option>
                ${[0, 1, 2, 3, 4, 5].map(n => `<option value="${n}">${n}</option>`).join('')}
              </select>
            </label>
            <div class="buttons">
              <button type="button" data-reveal disabled>Reveal</button>
              <button type="button" data-reset>Reset</button>
            </div>
          </div>
          <p data-feedback hidden></p>
          <p data-progress></p>
          <div class="explore">
            <svg viewBox="0 0 252 234" aria-hidden="true" focusable="false">
              ${rows.map(({ id }, i) => `
                <g class="slot" data-row="${id}" transform="translate(${2 + i * 51} 2)">
                  <rect width="46" height="44" rx="6"/>
                  <text x="23" y="28" text-anchor="middle">id ${id}</text>
                </g>`).join('')}
              <text x="6" y="71">Selected a</text>
              <text x="166" y="71">b.x</text>
              <text x="208" y="71">b.id</text>
              <g data-drawing></g>
            </svg>
            <div>
              <p data-selected></p>
              <p>Inner candidates (<code>b.id → b.x</code>) are ${candidateText}.</p>
              <div class="answers" data-answers hidden></div>
            </div>
          </div>
          <p class="sr-only" role="status" aria-live="polite" aria-atomic="true"></p>
        </section>`;

      const get = selector => root.querySelector(selector);
      const outer = get('[data-outer]');
      const guess = get('[data-guess]');
      const reveal = get('[data-reveal]');
      const drawing = get('[data-drawing]');
      const selected = get('[data-selected]');
      const answers = get('[data-answers]');
      const feedback = get('[data-feedback]');
      const progress = get('[data-progress]');
      const status = get('[role="status"]');
      const slots = root.querySelectorAll('[data-row]');
      const current = () => rows[outer.selectedIndex];
      const matchesFor = y => rows.filter(b => b.x === y);
      const progressText = () => `${explored.size} of ${rows.length} outer rows revealed.`;

      function checkCount(n) {
        const verdict = Number(guess.value) === n ? 'Correct.' : `You predicted ${guess.value}.`;
        const count = n === 1 ? 'is 1 match' : `are ${n} matches`;
        feedback.textContent = `${verdict} There ${count}.`;
        status.textContent = `Outer row ${current().id}. ${feedback.textContent} ${progressText()}`;
      }

      function render() {
        const { id, y } = current();
        const matches = revealed ? matchesFor(y) : [];
        const complete = explored.size === rows.length;
        progress.textContent = complete ? progressText()
          : `${progressText()} Reveal each row to see the full comparison.`;
        for (const slot of slots) slot.classList.toggle('selected', Number(slot.dataset.row) === id);
        selected.innerHTML = `Outer <code>a.id=${id}</code> supplies <code>a.y=${y}</code>.`;
        reveal.disabled = revealed || guess.value === '';

        drawing.innerHTML = `
          <rect class="outer" x="5" y="110" width="90" height="56" rx="6"/>
          <text x="14" y="132">a.id ${id}</text>
          <text class="key" x="14" y="153">a.y ${y}</text>
          <path class="keyline" d="M14 158H61"/>
          ${rows.map((b, i) => {
            const cy = 91 + 31 * i;
            const hit = matches.includes(b);
            return `
              ${hit ? `<path class="link" d="M99 149C121 149 130 ${cy} 152 ${cy}"/>
              <path class="tip" d="M153 ${cy}l-7 -4v8Z"/>` : ''}
              <rect class="${hit ? 'matched' : 'candidate'}" x="157" y="${cy - 12}" width="90" height="24" rx="5"/>
              <text class="key" x="174" y="${cy + 5}">${b.x}</text>
              <text x="222" y="${cy + 5}">${b.id}</text>`;
          }).join('')}
          ${revealed && !matches.length ? `
            <path class="stop" stroke-dasharray="4 3" d="M99 149H125"/>
            <path class="stop" d="M129 145l8 8m0 -8l-8 8"/>
            <rect class="empty" x="5" y="179" width="131" height="30" rx="6"/>
            <text x="14" y="199">No match</text>` : ''}`;

        feedback.hidden = answers.hidden = !revealed;
        if (!revealed) {
          feedback.textContent = '';
          answers.replaceChildren();
          return;
        }
        checkCount(matches.length);
        const why = matches.length ? `The linked rows all have <code>b.x=${y}</code>.`
          : `No candidate has <code>b.x=${y}</code>.`;
        answers.innerHTML = `
          <h4>Pairs from this row</h4>
          <p>${why}</p>
          <p>${matches.length ? `This row emits ${matches.map(b => `<code>${pair(id, b.id)}</code>`).join(', ')}.`
            : 'This row emits no pair.'} Change your count to check it again, or choose another outer row.</p>
          ${complete ? `
            <h4>Recorded result with OFF and ON</h4>
            <p>Both results follow <code>ORDER BY a.id,b.id</code>. Pairs from the chosen row, if any, have a double outline.</p>
            <ol class="pairs" role="list">${ordered.map(([a, b]) => `
              <li${a === id ? ' class="current"' : ''}><code>${pair(a, b)}</code></li>`).join('')}</ol>
            <p>The recorded ON plan lists <code>SCAN a</code> (outer), then <code>SCAN b</code> (inner). There is no OFF join plan in the file.</p>` : ''}
          <p>The links show which values match. They do not measure visits or cost.</p>`;
      }

      function restart(prefix = '') {
        guess.value = '';
        revealed = false;
        render();
        status.textContent = `${prefix}Outer row ${current().id}. Choose a match count. ${progressText()}`;
      }

      outer.addEventListener('change', () => restart(), { signal });
      get('svg').addEventListener('click', event => {
        const slot = event.target.closest('[data-row]');
        if (!slot) return;
        if (outer.value !== slot.dataset.row) {
          outer.value = slot.dataset.row;
          restart();
        }
        outer.focus();
      }, { signal });
      guess.addEventListener('change', () => {
        if (revealed && guess.value !== '') {
          checkCount(matchesFor(current().y).length);
          return;
        }
        const wasRevealed = revealed;
        revealed = false;
        render();
        const action = guess.value === '' ? 'Choose a match count.' : 'Prediction set. Reveal is ready.';
        const message = `${wasRevealed ? 'Prediction changed. ' : ''}${action} ${progressText()}`;
        if (status.textContent !== message) status.textContent = message;
      }, { signal });
      reveal.addEventListener('click', () => {
        if (revealed || guess.value === '') return;
        if (root.activeElement === reveal) guess.focus();
        explored.add(current().id);
        revealed = true;
        render();
      }, { signal });
      get('[data-reset]').addEventListener('click', () => {
        explored.clear();
        outer.selectedIndex = 0;
        restart('Reset. ');
      }, { signal });
      render();
    }

    disconnectedCallback() {
      this.#listeners?.abort();
      this.#listeners = undefined;
      this.shadowRoot.replaceChildren();
    }
  };
  Object.defineProperty(JoinLoops, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, JoinLoops);
}
