const elementName = 'sqlite-lab-outer-join';

function diagram(step, where) {
  const text = (x, y, label, classes = '') => `<text x="${x}" y="${y}" class="${classes}">${label}</text>`;
  const box = (x, y, width, height, classes = '') =>
    `<rect x="${x}" y="${y}" width="${width}" height="${height}" rx="5" class="${classes}"/>`;
  const line = (d, classes = '') => `<path d="${d}" class="${classes}"/>`;
  const arrow = (d, x, y, classes = '') =>
    line(d, classes) + line(`M${x - 6} ${y - 4}L${x} ${y}l-6 4`, `${classes} head`);
  const gridLabel = (x, label) => text(x, 23, label, 'literal centered');
  let height = 148;
  let rows = '';

  if (step < 3) {
    rows = text(8, 23, 'colors', 'literal') + text(312, 23, 'tags · stored', 'literal end')
      + box(8, 36, 106, 40) + text(20, 62, '1 · red', 'literal')
      + box(8, 96, 106, 40) + text(20, 122, '2 · blue', 'literal')
      + box(204, 40, 108, 60) + text(216, 64, 'id 1', 'literal') + text(216, 86, 'flag 1', 'literal');
    if (step === 1) {
      rows += arrow('M114 56H202', 202, 56, 'candidate')
        + line('M114 116H144L202 86', 'candidate') + line('M194 86h8l-4 7', 'candidate head');
    }
    if (step === 2) {
      height = 180;
      rows += arrow('M114 56H202', 202, 56, 'kept-line') + text(158, 46, 'Match', 'centered')
        + line('M114 116H161 M161 109V123', 'stop-line') + text(174, 122, 'No match')
        + text(160, 163, where ? 'ON t.id = c.id' : 'ON t.id = c.id AND t.flag = 1', 'literal centered');
    }
  } else if (step < 5) {
    rows = gridLabel(32, 'c.id') + gridLabel(88, 'c.name') + gridLabel(147, 't.id') + gridLabel(206, 't.flag');
    for (const blue of [false, true]) {
      const y = blue ? 96 : 38;
      const cy = y + 19;
      rows += box(8, y, 113, 38) + line(`M56 ${y}v38`)
        + text(32, cy + 6, blue ? '2' : '1', 'literal centered')
        + text(88, cy + 6, blue ? 'blue' : 'red', 'literal centered')
        + box(121, y, 118, 38, blue ? 'generated' : 'kept')
        + line(`M173 ${y}v38`, blue ? 'generated-line' : '')
        + text(147, cy + 6, blue ? 'NULL' : '1', 'literal centered')
        + text(206, cy + 6, blue ? 'NULL' : '1', 'literal centered');
      if (step === 3) {
        rows += text(248, cy - 1, blue ? 'New' : 'Stored') + text(248, cy + 17, blue ? 'cells' : 'tag');
      } else if (where && blue) {
        height = 179;
        rows += line(`M240 ${cy}H253 M253 ${cy - 7}v14`, 'stop-line') + text(261, cy + 6, 'Stops')
          + line('M206 135v11', 'generated-line') + text(206, 167, 'NULL = 1 is unknown', 'centered');
      } else {
        rows += arrow(`M240 ${cy}H255`, 255, cy, 'kept-line') + text(261, cy + 6, 'Kept');
      }
    }
  } else {
    height = where ? 102 : 148;
    rows = gridLabel(87, 'c.id') + gridLabel(146, 't.flag') + gridLabel(254, '(id, flag)');
    for (const blue of where ? [false] : [false, true]) {
      const y = blue ? 96 : 38;
      const cy = y + 19;
      rows += text(8, cy + 6, blue ? 'Blue' : 'Red') + box(60, y, 118, 38, 'kept') + line(`M114 ${y}v38`)
        + text(87, cy + 6, blue ? '2' : '1', 'literal centered');
      if (blue) rows += box(114, y, 64, 38, 'generated');
      rows += text(146, cy + 6, blue ? 'NULL' : '1', 'literal centered')
        + arrow(`M178 ${cy}H194`, 194, cy, 'kept-line') + box(196, y, 116, 38, 'kept')
        + text(254, cy + 6, blue ? '(2, NULL)' : '(1, 1)', 'literal centered');
    }
  }

  return `<svg viewBox="0 0 320 ${height}" width="320" height="${height}" aria-hidden="true" focusable="false">${rows}</svg>`;
}

const pending = [
  'Which rows will form candidate pairs?',
  'Which candidate pairs will satisfy ON?',
  'What will LEFT JOIN supply for a row without a match?',
  'Which joined rows will continue toward the result?',
  'Which tuples will appear, and in what order?'
];

const recorded = where => where ? 'The recorded result has only (1, 1).'
  : 'The recorded result is (1, 1) followed by (2, NULL).';

function describe(step, where) {
  switch (step) {
    case 0: return ['Stored input', 'Colors has red with id 1 and blue with id 2. Tags has one stored row with id 1 and flag 1.'];
    case 1: return ['Candidate pairs', 'The dashed links pair each color with the same stored tag as candidates for the ON test. There is still only one tag.'];
    case 2: return ['Match under ON', where
      ? 'ON tests t.id = c.id. Red matches the tag on id 1. Blue has id 2, so its link stops without a match.'
      : 'ON tests t.id = c.id AND t.flag = 1. Red matches on id 1 and the stored flag is 1. Blue has id 2, so its link stops without a match.'];
    case 3: return ['Add NULLs for blue', 'The left join carries red and its matched tag forward. For blue it creates the two dashed cells, t.id and t.flag, both NULL. Neither NULL came from storage.'];
    case 4: return [where ? 'Apply WHERE' : 'Continue without WHERE', where
      ? 'WHERE tests t.flag = 1 on the joined rows. Red passes. For blue, NULL = 1 is unknown, so its row stops here.'
      : 'There is no WHERE filter. Both joined rows continue, including blue with its two generated cells.'];
    default: return ['Ordered projection', `${recorded(where)} ${where
      ? 'The arrow leads from red to the projected c.id and t.flag. ORDER BY c.id sets the display order.'
      : 'ORDER BY c.id sets the display order. Each arrow leads from a joined row to its projected c.id and t.flag. Blue’s generated flag is visible in the result.'}`];
  }
}

const revision = 'sqlite.outer-join@74ba6738331a29021bfc71de5656a8488e5e2549c81052a0f95a46d7e52c1d27';
const registered = customElements.get(elementName);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + elementName);
  }
} else {
  const OuterJoin = class extends HTMLElement {
    #root = this.attachShadow({ mode: 'open' });
    #listeners;

    connectedCallback() {
      if (this.#listeners) return;
      this.#listeners = new AbortController();
      const { signal } = this.#listeners;
      const root = this.#root;
      root.innerHTML = `
        <style>
          :host { display: block; color: #132e46; font: 1rem/1.45 system-ui, sans-serif; }
          * { box-sizing: border-box; }
          section { background: #f7fafc; border: 1px solid #b7c6d1; border-radius: 12px; padding: 16px; }
          h3, p { margin: 0; }
          h3 { font-size: 1.15rem; margin-block-end: 12px; }
          .cue { color: #425b70; font-size: .875rem; }
          .choices { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 215px), 1fr)); gap: 8px 12px; }
          label { display: grid; align-content: end; gap: 4px; min-width: 0; }
          select, button { width: 100%; min-width: 44px; min-height: 44px; border: 1px solid #425b70;
            border-radius: 6px; padding: 6px 8px; background: #fff; color: #132e46; font: inherit; }
          button:not(:disabled) { cursor: pointer; }
          button:disabled { background: #e6edf2; color: #425b70; border-color: #b7c6d1; }
          :focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
          .step { margin-block: 14px 5px; font-weight: 700; }
          .drawing { margin-block: 8px; }
          svg { display: block; width: 100%; max-width: 440px; height: auto; margin-inline: auto; }
          svg text { font: 16px system-ui, sans-serif; fill: #132e46; }
          .literal { font-family: ui-monospace, monospace; }
          .centered { text-anchor: middle; }
          .end { text-anchor: end; }
          svg rect { fill: #fff; stroke: #425b70; }
          svg path { fill: none; stroke: #132e46; stroke-width: 1.5; }
          .candidate { stroke: #175797; stroke-dasharray: 4 3; }
          .head { stroke-dasharray: none; }
          .kept { fill: #d8f3ed; stroke: #00685e; }
          .kept-line { stroke: #00685e; stroke-width: 2; }
          .generated, .generated-line { stroke: #175797; stroke-dasharray: 4 3; }
          .generated { fill: #e2efff; }
          .stop-line { stroke: #963619; stroke-width: 2; stroke-dasharray: 7 2; }
          .buttons { display: grid; grid-template-columns: repeat(3, minmax(44px, 1fr)); gap: 8px; margin-block-start: 12px; }
          .prompt, .note { margin-block-start: 10px; }
          .sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden;
            clip-path: inset(50%); white-space: nowrap; }
        </style>
        <section aria-label="LEFT JOIN trace. Does blue reach the result?">
          <p class="cue">010 / 01 · Logical row trace</p>
          <h3>Does blue reach the result?</h3>
          <div class="choices">
            <label>Flag condition
              <select class="mode"><option value="on">In ON</option><option value="where">In WHERE</option></select>
            </label>
            <label>Will blue reach the result?
              <select class="prediction"><option value="">Choose a prediction</option><option value="yes">Yes</option><option value="no">No</option></select>
            </label>
          </div>
          <div class="buttons">
            <button type="button" class="back">Back</button>
            <button type="button" class="next">Next</button>
            <button type="button" class="reset">Reset</button>
          </div>
          <p class="step"></p>
          <p class="note" hidden></p>
          <div class="drawing"></div>
          <p class="current"></p>
          <p class="prompt"></p>
          <p class="sr" role="status" aria-live="polite" aria-atomic="true"></p>
        </section>`;

      const find = selector => root.querySelector(selector);
      const mode = find('.mode'), prediction = find('.prediction');
      const back = find('.back'), next = find('.next'), reset = find('.reset');
      const heading = find('.step'), drawing = find('.drawing'), current = find('.current');
      const prompt = find('.prompt'), note = find('.note'), status = find('[role="status"]');
      let step = 0;
      let started = false;

      const render = (action, redraw = true) => {
        const where = mode.value === 'where';
        const [title, detail] = describe(step, where);
        const finished = step === 5;
        const focus = root.activeElement;
        if (redraw) {
          heading.textContent = `Step ${step + 1} of 6 · ${title}`;
          drawing.innerHTML = diagram(step, where);
          current.textContent = detail;
          prompt.textContent = pending[step] ?? '';
          prompt.hidden = finished;
        }
        back.disabled = step === 0;
        next.disabled = finished || !prediction.value;
        let feedback = '';
        if (finished && prediction.value) {
          const correct = prediction.value === (where ? 'no' : 'yes');
          const reason = where
            ? 'Blue’s generated flag makes t.flag = 1 unknown. WHERE keeps only true conditions.'
            : 'The join gives unmatched blue a NULL flag. With no WHERE filter, blue stays.';
          feedback = `${correct ? 'Your prediction fits.' : 'Revise your prediction.'} ${reason}`;
        }
        note.textContent = finished ? feedback || 'Choose a prediction to check it against this result.'
          : prediction.value ? '' : started ? 'Choose a prediction to continue.' : 'Predict to start the trace.';
        note.hidden = !note.textContent;

        if (focus === next && next.disabled) (finished ? back : prediction).focus();
        if (focus === back && back.disabled) (next.disabled ? prediction : next).focus();
        if (action === 'step') status.textContent = finished
          ? `Step 6. ${recorded(where)} ${feedback}`
          : `Step ${step + 1}. ${title}. ${detail} ${pending[step]}`;
        if (action === 'prediction') status.textContent = finished ? note.textContent
          : prediction.value ? 'Prediction set. Next is available.' : 'Choose a prediction to continue.';
        if (action === 'restart') status.textContent = `Start again with the stored rows. Choose a prediction. ${pending[0]}`;
      };
      const restart = () => {
        step = 0;
        started = false;
        prediction.value = '';
        render('restart');
      };
      mode.addEventListener('change', restart, { signal });
      prediction.addEventListener('change', () => {
        if (!started && prediction.value) {
          started = true;
          step = 1;
          render('step');
        } else {
          render('prediction', false);
        }
      }, { signal });
      find('.buttons').addEventListener('keydown', event => {
        if (event.key === 'Enter' && event.repeat) event.preventDefault();
      }, { signal });
      back.addEventListener('click', event => {
        if (event.detail > 1) return;
        if (step > 0) { step--; render('step'); }
      }, { signal });
      next.addEventListener('click', event => {
        if (event.detail > 1) return;
        if (step < 5 && prediction.value) { step++; render('step'); }
      }, { signal });
      reset.addEventListener('click', () => {
        mode.value = 'on';
        restart();
      }, { signal });
      render();
    }

    disconnectedCallback() {
      this.#listeners?.abort();
      this.#listeners = undefined;
      this.#root.replaceChildren();
    }
  };
  Object.defineProperty(OuterJoin, 'sqliteLabRevision', { value: revision });
  customElements.define(elementName, OuterJoin);
}
