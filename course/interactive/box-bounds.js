const original = [[1, 0, 2, 0, 2], [2, 5, 6, 5, 6]];
const cases = [
  {
    label: 'Original boxes', source: '037 / 01', point: [1, 1], boxes: original,
    answer: 1, outcome: 'Recorded SELECT returned id 1.',
    why: 'Box 1 passes all four tests. The point is below both lower bounds of box 2.'
  },
  {
    label: 'Moved box 1', source: '037 / 02 · separate connection', point: [1, 1],
    boxes: [[1, 3, 4, 3, 4], original[1]],
    answer: 4, outcome: 'Recorded SELECT succeeded with zero rows.',
    why: 'The point is below both lower bounds of each stored box.'
  },
  {
    label: 'Hypothetical edge point', source: 'Hypothetical · original boxes from 037 / 01',
    point: [2, 1], boxes: original,
    answer: 1, outcome: 'The SELECT would return id 1.',
    why: 'For box 1, maxx and x are both 2. The inclusive test passes at equality. Box 2 still misses.'
  },
  {
    label: 'Proposed bounds', source: '037 / 03 · separate connection', proposal: [2, 1, 0, 1],
    answer: 3, outcome: 'Recorded INSERT error <code>rtree constraint failed: boxes.(minx&lt;=maxx) (19)</code>. The following <code>SELECT count(*)</code> succeeded and returned <strong>0</strong>.',
    why: 'The proposed minimum x is greater than the maximum x. The INSERT stores no row.'
  }
];
const containmentChoices = ['Only id 1', 'Only id 2', 'Both ids', 'No rows'];
const proposalChoices = ['INSERT succeeds, count is 1', 'INSERT succeeds, count is 0', 'INSERT fails, count is 0'];
const choices = labels => '<option value="" disabled selected>Choose a prediction</option>' +
  labels.map((label, i) => `<option value="${i + 1}">${label}</option>`).join('');
const svg = (height, content) =>
  `<svg viewBox="0 0 252 ${height}" width="252" height="${height}" aria-hidden="true">${content}</svg>`;
const diamond = (x, y) => `<path class="point" d="M${x} ${y - 5}l5 5 -5 5 -5 -5Z"/>`;

function boxTests([id, minx, maxx, miny, maxy], [x, y]) {
  return {
    id,
    axes: [
      { axis: 'x', low: minx, high: maxx, p: x, passes: [minx <= x, maxx >= x] },
      { axis: 'y', low: miny, high: maxy, p: y, passes: [miny <= y, maxy >= y] }
    ]
  };
}
const contains = test => test.axes.every(axis => axis.passes.every(Boolean));

function plane({ boxes, point: [x, y] }, tests) {
  const px = n => 32 + 29 * n;
  const py = n => 197 - 29 * n;
  const ticks = Array.from({ length: 7 }, (_, i) => `
    <path class="ink" d="M${px(i)} 197v5 M27 ${py(i)}h5"/>
    <text x="${px(i)}" y="218" text-anchor="middle">${i}</text>
    ${i ? `<text x="21" y="${py(i) + 5}" text-anchor="end">${i}</text>` : ''}`).join('');
  const rectangles = boxes.map(([id, minx, maxx, miny, maxy], i) => {
    const left = px(minx), top = py(maxy), width = px(maxx) - left;
    const state = tests ? (contains(tests[i]) ? ' kept' : ' missed') : '';
    const center = left + width / 2;
    return `<rect class="box${state}" x="${left}" y="${top}" width="${width}" height="${py(miny) - top}"/>
      <path class="ink" d="M${center} ${top - 6}v6"/>
      <text x="${center}" y="${top - 9}" text-anchor="middle">${id}</text>`;
  }).join('');
  return svg(229, `<path class="ink" d="M32 13V197H224"/>
    <text x="42" y="21">y</text><text x="231" y="202">x</text>${ticks}
    ${rectangles}
    <path class="projection" d="M32 ${py(y)}H${px(x)}V197"/>
    ${diamond(px(x), py(y))}`);
}

// Both axis tracks keep the same scale as the plane. Each endpoint leads to its test.
function testPanel(test) {
  const track = ({ axis, low, high, p, passes }, y) => {
    const a = 32 + 29 * low, b = 32 + 29 * high;
    const label = (pass, expression, x) =>
      `<text class="literal ${pass ? 'pass' : 'fail'}" x="${x}" y="${y + 29}">${pass ? '✓' : '×'} ${expression}</text>`;
    return `<text x="13" y="${y + 5}">${axis}</text>
      <path class="ink" d="M32 ${y}H206"/>
      <path class="span" d="M${a} ${y}H${b} M${a} ${y - 6}v12 M${b} ${y - 6}v12"/>
      <path class="projection" d="M${a} ${y + 6}L60 ${y + 16} M${b} ${y + 6}L184 ${y + 16}"/>
      ${diamond(32 + 29 * p, y)}
      ${label(passes[0], `min${axis} ${low} ≤ ${p}`, 12)}
      ${label(passes[1], `max${axis} ${high} ≥ ${p}`, 132)}`;
  };
  return svg(134, `<text class="panel-title" x="12" y="19">Box ${test.id} · ${contains(test) ? 'all four pass' : 'outside'}</text>
    ${track(test.axes[0], 39)}${track(test.axes[1], 93)}`);
}

function describeTests(tests) {
  return `<ul>${tests.map(({ id, axes }) => `<li>Box ${id}. ${axes.map(({ axis, low, high, p, passes }) =>
    `min${axis} ${low} ≤ ${p} ${passes[0] ? 'passes' : 'fails'}, max${axis} ${high} ≥ ${p} ${passes[1] ? 'passes' : 'fails'}`).join('. ')}.</li>`).join('')}</ul>`;
}

function proposalDiagram([minx, maxx, miny, maxy], revealed) {
  return svg(138, `<text class="panel-title" x="12" y="21">Proposed endpoints</text>
    <text class="literal" x="75" y="49" text-anchor="middle">maxx = ${maxx}</text>
    <text class="literal" x="177" y="49" text-anchor="middle">minx = ${minx}</text>
    <path class="ink" d="M36 69H216 M75 62v14 M177 62v14"/>
    <text x="225" y="74">x</text>
    <path class="${revealed ? 'rejected' : 'ink'}" d="M177 91H75l8 -5 M75 91l8 5"/>
    <text class="literal" x="126" y="121" text-anchor="middle">miny = ${miny} · maxy = ${maxy}</text>`);
}

const shell = `
  <style>
    :host { display: block; color: #132e46; font: 1rem/1.45 system-ui, sans-serif; }
    *, *::before, *::after { box-sizing: border-box; }
    [hidden] { display: none !important; }
    section { background: #f7fafc; border: 1px solid #425b70; border-radius: 12px; padding: 12px; }
    h3, p { margin: 0 0 .5rem; }
    h3 { font-size: 1.2rem; }
    .note, .source { color: #425b70; font-size: .875rem; }
    .controls, .actions, .drawing { display: flex; flex-wrap: wrap; gap: 8px; }
    .controls { margin-top: .75rem; align-items: end; }
    .controls > label { flex: 1 1 244px; min-width: 0; font-weight: 650; }
    .actions { margin-top: 8px; }
    button, select { min-width: 44px; min-height: 44px; border: 1px solid #425b70; border-radius: 6px;
      background: #fff; color: #132e46; padding: 6px 10px; font: inherit; }
    select { display: block; width: 100%; margin-top: 4px; }
    button:enabled { cursor: pointer; }
    button:disabled, select:disabled { background: #edf2f6; color: #425b70; border-style: dashed; opacity: 1; }
    :focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
    .drawing { margin: 12px 0 8px; justify-content: center; align-items: start; }
    .diagram { flex: 0 1 252px; min-width: 0; }
    svg { display: block; width: 100%; height: auto; background: #fff; border: 1px solid #425b70; border-radius: 8px; }
    svg + svg { margin-top: 6px; }
    svg text { font: 14px system-ui, sans-serif; fill: #132e46; }
    svg .panel-title { font-weight: 700; }
    svg .literal { font: 13px ui-monospace, monospace; }
    svg .ink, svg .projection, svg .span, svg .rejected { fill: none; stroke: #425b70; stroke-width: 1.4; }
    svg .projection { stroke-dasharray: 3 3; }
    svg .span { stroke: #175797; stroke-width: 3; }
    svg .rejected { stroke: #963619; stroke-width: 2; }
    svg .box { fill: #e2efff; stroke: #175797; stroke-width: 1.5; }
    svg .kept { fill: #d8f3ed; stroke: #00685e; stroke-width: 2; }
    svg .missed, svg .storage { stroke-dasharray: 4 3; }
    svg .storage { fill: #f7fafc; stroke: #425b70; }
    svg .point { fill: #132e46; }
    svg .pass { fill: #00685e; }
    svg .fail { fill: #963619; }
    .result { margin-top: 8px; padding: 8px 10px; background: #fff;
      border-inline-start: 3px solid #00685e; overflow-wrap: anywhere; }
    .result.rejection { border-color: #963619; background: #ffebdf; }
    .result p:last-child { margin-bottom: 0; }
    .sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden;
      clip-path: inset(50%); white-space: nowrap; }
  </style>
  <section aria-label="R*Tree box bounds prediction">
    <p class="source" id="source"></p>
    <h3>Trace the bounds</h3>
    <p id="inputs"></p>
    <p class="note" id="gate">Reveal the original case to unlock comparisons.</p>
    <div class="controls">
      <label>Case <select id="case" aria-describedby="gate" disabled></select></label>
      <label><span id="question"></span><select id="prediction"></select></label>
    </div>
    <div class="actions">
      <button type="button" id="reveal" disabled>Reveal</button>
      <button type="button" id="reset">Reset</button>
    </div>
    <div class="result" id="result" hidden>
      <p id="outcome"></p><p id="feedback"></p>
    </div>
    <div class="drawing">
      <div class="diagram" id="plot"></div>
      <div class="diagram" id="tests" hidden></div>
    </div>
    <p class="note" id="track-note" hidden>Follow each end of an x or y span to its test against the diamond.</p>
    <div class="sr" id="test-text"></div>
    <div class="sr" id="status" role="status" aria-live="polite" aria-atomic="true"></div>
  </section>`;

class BoxBounds extends HTMLElement {
  #listeners;
  #case = 0;
  #revealed = false;
  #unlocked = false;

  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
  }

  connectedCallback() {
    if (this.#listeners) return;
    const root = this.shadowRoot;
    root.innerHTML = shell;
    this.#listeners = new AbortController();
    const { signal } = this.#listeners;
    this.#get('case').addEventListener('change', () => {
      this.#case = this.#get('case').selectedIndex;
      this.#start(`${cases[this.#case].label}. Make a prediction.`);
    }, { signal });
    this.#get('prediction').addEventListener('change', () => {
      if (this.#revealed) this.#feedback(true);
      else {
        const ready = Boolean(this.#get('prediction').value);
        this.#get('reveal').disabled = !ready;
        const message = 'Prediction set. Reveal is ready.';
        if (ready && this.#get('status').textContent !== message) this.#announce(message);
      }
    }, { signal });
    this.#get('reveal').addEventListener('click', () => this.#reveal(), { signal });
    this.#get('reset').addEventListener('click', () => this.#reset('Reset to the original boxes. Make a prediction.'), { signal });
    this.#reset();
  }

  disconnectedCallback() {
    this.#listeners?.abort();
    this.#listeners = undefined;
    this.shadowRoot.replaceChildren();
  }

  #get(id) { return this.shadowRoot.getElementById(id); }
  #announce(text) { this.#get('status').textContent = text; }

  #syncCases() {
    const select = this.#get('case');
    select.innerHTML = (this.#unlocked ? cases : cases.slice(0, 1))
      .map(({ label }) => `<option>${label}</option>`).join('');
    select.selectedIndex = this.#case;
    select.disabled = !this.#unlocked;
    this.#get('gate').textContent = this.#unlocked ? 'Choose a case to start a fresh prediction.' :
      'Reveal the original case to unlock comparisons.';
  }

  #reset(message = '') {
    this.#case = 0;
    this.#unlocked = false;
    this.#syncCases();
    this.#start(message);
  }

  #start(message) {
    const current = cases[this.#case];
    this.#revealed = false;
    this.#get('source').textContent = current.source;
    this.#get('question').textContent = current.proposal ? 'What will the INSERT and count show?' :
      'Which IDs will the SELECT return?';
    this.#get('prediction').innerHTML = choices(current.proposal ? proposalChoices : containmentChoices);
    this.#get('reveal').disabled = true;
    this.#get('result').hidden = true;
    this.#get('outcome').textContent = '';
    this.#get('feedback').textContent = '';
    this.#draw();
    this.#announce(message);
  }

  #draw() {
    const current = cases[this.#case];
    const plot = this.#get('plot'), tests = this.#get('tests');
    const tested = this.#revealed;
    tests.hidden = !tested;
    this.#get('track-note').hidden = !tested || Boolean(current.proposal);
    tests.textContent = '';
    this.#get('test-text').textContent = '';
    if (current.proposal) {
      const [minx, maxx, miny, maxy] = current.proposal;
      this.#get('inputs').textContent = `The table starts empty. The proposed box has minx=${minx}, maxx=${maxx}, miny=${miny} and maxy=${maxy}.`;
      plot.innerHTML = proposalDiagram(current.proposal, tested);
      if (tested) tests.innerHTML = svg(138, `<text class="panel-title" x="12" y="21">After the INSERT error</text>
        <rect class="storage" x="12" y="35" width="228" height="88" rx="7"/>
        <text x="24" y="58">Stored boxes</text>
        <text x="24" y="89" class="literal">count(*) = 0</text>
        <text x="24" y="110">Count query succeeded</text>`);
    } else {
      const spans = current.boxes.map(([id, lo, hi]) => `Box ${id} spans ${lo}..${hi} on both axes.`);
      this.#get('inputs').textContent = `The diamond marks (${current.point.join(',')}). ${spans.join(' ')}`;
      const checks = tested ? current.boxes.map(box => boxTests(box, current.point)) : null;
      plot.innerHTML = plane(current, checks);
      if (checks) {
        tests.innerHTML = checks.map(testPanel).join('');
        this.#get('test-text').innerHTML = describeTests(checks);
      }
    }
  }

  #reveal() {
    const guess = this.#get('prediction');
    if (this.#revealed || !guess.value) return;
    this.#revealed = true;
    const current = cases[this.#case];
    this.#draw();
    this.#get('result').classList.toggle('rejection', Boolean(current.proposal));
    const outcome = this.#get('outcome');
    outcome.innerHTML = current.outcome;
    this.#get('result').hidden = false;
    this.#feedback(false);
    if (!this.#unlocked) {
      this.#unlocked = true;
      this.#syncCases();
    }
    if (this.shadowRoot.activeElement === this.#get('reveal')) guess.focus();
    this.#get('reveal').disabled = true;
    this.#announce(`${outcome.textContent} ${this.#get('feedback').textContent}`);
  }

  #feedback(announce) {
    const current = cases[this.#case];
    const correct = Number(this.#get('prediction').value) === current.answer;
    const text = `${correct ? 'Your prediction matches.' : 'Try revising your prediction.'} ${current.why}`;
    this.#get('feedback').textContent = text;
    if (announce) this.#announce(text);
  }
}

const tag = 'sqlite-lab-box-bounds';
const revision = 'sqlite.box-bounds@4593a282325d6f597f869b3283fd132fc3daf74096fb3fb71a50f109b2877b40';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  Object.defineProperty(BoxBounds, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, BoxBounds);
}
