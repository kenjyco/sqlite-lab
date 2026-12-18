const begins = ['Begins a transaction', 'Reports a busy error'];
const reads = ['Reads 0', 'Reads 1', 'Reads 2'];
const full = ['Incomplete checkpoint', 'Complete checkpoint', 'Statement error'];
const busy = 'Runtime error: database is locked (5)';

// Each entry is one acknowledged group. The view describes its end boundary.
function step(ack, input, sql, question, choices, correct, result, reason, view) {
  return { ack, input, sql, question, choices, correct, result, reason, view };
}

const schedules = {
  DELETE: [
    step('A-reserved', 'A loads file 02', 'BEGIN IMMEDIATE;',
      'What happens when A tries to begin?', begins, 0,
      'A returned to the prompt after BEGIN IMMEDIATE.', 'Neither connection held a writer reservation at readiness.',
      { n: 0, a: 'writer' }),
    step('B-tried', 'B enters a manual statement', 'BEGIN IMMEDIATE;',
      'What happens when B tries to begin?', begins, 1,
      `B’s BEGIN IMMEDIATE failed. ${busy}`, 'A already held the writer reservation. B did not start a transaction.',
      { n: 0, a: 'writer', cross: true, cue: 'B’s BEGIN blocked', tone: 'stop' }),
    step('A-released', 'A loads file 03', 'ROLLBACK;',
      'What stays open on A after ROLLBACK?', ['A’s write transaction', 'No transaction'], 1,
      'A returned to the prompt after ROLLBACK.', 'Rolling back ended A’s transaction and released its writer reservation.',
      { n: 0, cue: 'A released its reservation' }),
    step('B-done', 'B loads file 04', 'BEGIN IMMEDIATE;\nUPDATE counter SET n=1;\nCOMMIT;\nSELECT n FROM counter;',
      'What will B’s SELECT report?', reads, 1,
      'B began, updated, committed and read 1.', 'A had released its reservation. B’s SELECT ran after B committed 1.',
      { n: 1, bRead: 1, commit: true, cue: 'B committed its update' }),
    step('A-reading', 'A loads file 05', 'BEGIN DEFERRED;\nSELECT n FROM counter;',
      'What will A’s SELECT report?', reads, 1,
      'A began DEFERRED and read 1.', 'The SELECT established a read transaction on committed 1. There was no transaction ending in this group.',
      { n: 1, reader: 1 }),
    step('B-commit-tried', 'B loads file 06, then enters COMMIT manually', 'BEGIN IMMEDIATE;\nUPDATE counter SET n=2;\nCOMMIT;',
      'What happens at B’s manual COMMIT?', ['It commits', 'Busy, update stays pending', 'Busy, update is discarded'], 1,
      `B’s BEGIN and UPDATE succeeded. Its manual COMMIT failed. ${busy}`, 'A’s reader prevented the COMMIT. A busy COMMIT leaves B’s transaction open with 2 still pending.',
      { n: 1, reader: 1, b: 'writer', pending: 2, commitBlock: true, cue: 'B’s COMMIT blocked', tone: 'stop' }),
    step('A-read-ended', 'A loads file 03', 'ROLLBACK;',
      'What happens to B’s update when A rolls back?', ['It stays pending', 'It is committed', 'It is discarded'], 0,
      'A returned to the prompt after ROLLBACK.', 'A ended only its own transaction. B still has a pending update and has not committed it.',
      { n: 1, b: 'writer', pending: 2, cue: 'A released its read view' }),
    step('B-committed', 'B loads file 07 for the single scheduled retry', 'COMMIT;\nSELECT n FROM counter;',
      'What will B read after attempting COMMIT again?', reads, 2,
      'The COMMIT retry reported no error. B then read 2.', 'After A released its reader, B committed the pending 2 without another UPDATE. B could also read its own pending changes, so its row alone cannot prove commitment. Look for evidence from a different connection.',
      { n: 2, bRead: 2, commit: true, cue: 'Pending 2 became committed' }),
    step('A-exclusive', 'A loads file 08', 'BEGIN EXCLUSIVE;',
      'What happens when A tries to begin?', begins, 0,
      'A returned to the prompt after BEGIN EXCLUSIVE.', 'B’s transaction and its subsequent SELECT had finished. A could take exclusive access.',
      { n: 2, a: 'exclusive' }),
    step('B-read-tried', 'B enters a manual statement', 'SELECT n FROM counter;',
      'What will B’s SELECT report?', ['Returns 2', 'Succeeds with zero rows', 'Reports a busy error'], 2,
      `B’s SELECT failed and produced no data row. ${busy}`, 'A held exclusive access in DELETE mode. The diagnostic means the SELECT failed before returning a row.',
      { n: 2, a: 'exclusive', cross: true, cue: 'B’s SELECT blocked', tone: 'stop' }),
    step('A-exclusive-ended', 'A loads file 03', 'ROLLBACK;',
      'Does A still hold exclusive access after ROLLBACK?', ['Yes', 'No'], 1,
      'A returned to the prompt after ROLLBACK.', 'ROLLBACK ended A’s exclusive transaction. A had made no update there.',
      { n: 2, cue: 'A released exclusive access' }),
    step('B-final', 'B loads file 09', 'SELECT n FROM counter;',
      'What will B’s SELECT report now?', ['Returns 2', 'Succeeds with zero rows', 'Reports a busy error'], 0,
      'B’s SELECT returned 2.', 'A’s exclusive transaction had ended. No subsequent change to the committed 2 occurred in this schedule.',
      { n: 2, bRead: 2 }),
  ],
  WAL: [
    step('A-snapshot', 'A loads file 02', 'BEGIN;\nSELECT n FROM counter;',
      'What will A’s SELECT report?', reads, 0,
      'A began and read 0.', 'The fixture supplied committed 0. The SELECT established a snapshot in A’s open transaction.',
      { n: 0, reader: 0 }),
    step('B-committed', 'B loads file 03', 'BEGIN IMMEDIATE;\nUPDATE counter SET n=1;\nCOMMIT;\nSELECT n FROM counter;',
      'What will B’s SELECT report?', ['Reads 0', 'Reads 1', 'Reports a busy error'], 1,
      'B began, updated, committed and read 1.', 'WAL let B commit while A kept its snapshot. B’s SELECT ran after that commit.',
      { n: 1, reader: 0, bRead: 1, commit: true, cue: 'B committed its update' }),
    step('A-old', 'A loads file 04 inside its transaction', 'SELECT n FROM counter;',
      'What will A’s SELECT report in that transaction?', reads, 0,
      'A read 0 again.', 'A was still using the snapshot established by its first SELECT. B’s commit did not replace that view.',
      { n: 1, reader: 0 }),
    step('B-checkpoint-tried', 'B loads file 05', 'PRAGMA wal_checkpoint(FULL);',
      'What will B’s FULL checkpoint report?', full, 0,
      'B’s FULL checkpoint returned busy|log|checkpointed = 1|1|0.', 'A still needed the older view. The PRAGMA returned a row reporting incomplete progress, with one frame in the log and none checkpointed.',
      { n: 1, reader: 0, checkpoint: 'limited', cue: 'FULL row  1 | 1 | 0' }),
    step('A-promotion-tried', 'A enters a manual statement', 'UPDATE counter SET n=2;',
      'What happens when A tries to write?', ['Updates in A’s transaction', 'Busy, A keeps its read view', 'Busy, A’s transaction ends'], 1,
      `A’s UPDATE failed. ${busy}`, 'A could not promote its stale snapshot after B committed a newer version. Its read transaction remained open and no 2 was written.',
      { n: 1, reader: 0, promotionBlocked: true, cue: 'A’s UPDATE blocked', tone: 'stop' }),
    step('A-new', 'A loads file 06', 'ROLLBACK;\nBEGIN;\nSELECT n FROM counter;\nCOMMIT;',
      'What will A’s SELECT report after ROLLBACK and BEGIN?', reads, 1,
      'A rolled back, began again, read 1 and committed.', 'ROLLBACK ended the old snapshot. The fresh SELECT established a new one before another checkpoint, and COMMIT ended that read transaction too.',
      { n: 1, aRead: 1, cue: 'A refreshed, then committed' }),
    step('B-checkpoint-done', 'B loads file 05 again', 'PRAGMA wal_checkpoint(FULL);',
      'What will B’s FULL checkpoint report this time?', full, 1,
      'B’s FULL checkpoint returned busy|log|checkpointed = 0|1|1.', 'A no longer held the old view, and its fresh transaction had also ended. The single log frame was checkpointed.',
      { n: 1, checkpoint: 'complete', cue: 'FULL row  0 | 1 | 1' }),
    step('A-writer', 'A loads file 07', 'BEGIN IMMEDIATE;',
      'What happens when A tries to begin?', begins, 0,
      'A returned to the prompt after BEGIN IMMEDIATE.', 'The writer slot was free before A ran BEGIN IMMEDIATE.',
      { n: 1, a: 'writer' }),
    step('B-writer-tried', 'B enters a manual statement', 'BEGIN IMMEDIATE;',
      'What happens when B tries to begin?', begins, 1,
      `B’s BEGIN IMMEDIATE failed. ${busy}`, 'A already held the single writer slot. B never began a transaction. A’s earlier UPDATE failed while A already had one open.',
      { n: 1, a: 'writer', cross: true, cue: 'B’s BEGIN blocked', tone: 'stop' }),
    step('A-released', 'A loads file 08', 'ROLLBACK;',
      'What stays open on A after ROLLBACK?', ['A’s write transaction', 'No transaction'], 1,
      'A returned to the prompt after ROLLBACK.', 'A’s transaction ended and the writer reservation was released.',
      { n: 1, cue: 'A released its reservation' }),
    step('B-released', 'B loads file 09', 'BEGIN IMMEDIATE;\nROLLBACK;',
      'What will happen at B’s BEGIN IMMEDIATE?', begins, 0,
      'B began IMMEDIATE and rolled back.', 'A had released the writer slot. B acquired it and then released it in the same group, without updating the counter.',
      { n: 1, cue: 'B acquired and released' }),
  ],
};

// SVG markup interpolates only fixed trace values and geometry.
function checkpointPath(limited) {
  return `<rect class="prior" x="6" y="229" width="128" height="61" rx="7"/>
    <rect class="${limited ? 'plain' : 'scope'}" x="186" y="229" width="128" height="61" rx="7"/>
    <text class="strong" x="70" y="253">WAL log</text>
    <text x="70" y="276">1 logged frame</text>
    <text class="strong" x="250" y="253">Main file</text>
    <text x="250" y="276">${limited ? '0 copied' : '1 copied'}</text>
    ${limited
      ? '<path class="link" d="M76 194V212H160V250"/><path class="stop-line" d="M134 260H152"/><path class="stop-bar" d="M147 255L152 260L147 265 M160 250V270"/>'
      : '<text x="160" y="218">A’s read transaction ended</text><path class="link" d="M134 260H186 M180 255L186 260L180 265"/>'}`;
}

function diagram(v) {
  function lane(who, x, scope, read, detail) {
    const middle = x + 70;
    return `<rect class="lane" x="${x}" y="4" width="140" height="110" rx="8"/>
      <text class="strong" x="${middle}" y="27">Connection ${who}</text>
      ${scope ? `<rect class="scope" x="${x + 6}" y="39" width="128" height="67" rx="7"/>` : ''}
      <text x="${middle}" y="65">${scope || 'Idle'}</text>
      ${detail ? `<text class="literal" x="${middle}" y="91">${detail}</text>` : ''}
      ${read !== undefined ? `<text class="observed" x="${middle}" y="91">Read returned ${read}</text>` : ''}`;
  }
  const old = v.reader !== undefined && v.reader !== v.n;
  const leftScope = v.reader !== undefined ? 'Read txn'
    : v.a === 'exclusive' ? 'Exclusive txn' : v.a ? 'Write txn' : '';
  const cueY = v.checkpoint ? 306 : v.promotionBlocked ? 246 : 207;
  return `${lane('A', 6, leftScope, v.aRead, v.reader === undefined ? '' : `View n = ${v.reader}`)}
    ${lane('B', 174, v.b ? 'Write txn' : '', v.bRead, v.pending === undefined ? '' : `Pending ${v.pending}`)}
    ${v.cross ? '<path class="stop-line" d="M180 61H157"/><path class="stop-bar" d="M157 53V69"/>' : ''}
    ${v.reader !== undefined ? `<path class="link" d="${old ? 'M76 151V108' : 'M198 151V132H76V108'} M71 114L76 108L81 114"/>` : ''}
    ${v.commit ? '<path class="link" d="M244 114V149 M239 143L244 149L249 143"/>' : ''}
    ${v.commitBlock ? '<path class="stop-line" d="M244 106V135"/><path class="stop-bar" d="M235 135H253"/>' : ''}
    ${old ? `<rect class="prior" x="6" y="151" width="140" height="43" rx="7"/>
      <text x="76" y="178">Older n = ${v.reader}</text>` : ''}
    <rect class="current" x="174" y="151" width="140" height="43" rx="7"/>
    <text x="244" y="178">Committed n = ${v.n}</text>
    ${v.checkpoint ? checkpointPath(v.checkpoint === 'limited') : ''}
    ${v.promotionBlocked ? '<path class="stop-line" d="M76 194V226"/><path class="stop-bar" d="M71 221L76 226L81 221 M67 234H85"/>' : ''}
    ${v.cue ? `<rect class="${v.tone === 'stop' ? 'blocked' : 'current'}" x="6" y="${cueY}" width="308" height="31" rx="7"/>
      <text x="160" y="${cueY + 21}">${v.cue}</text>` : ''}`;
}

function describe(v) {
  const a = v.reader !== undefined ? `A’s SELECT has returned. Its read transaction stays open with a view of ${v.reader}.`
    : v.a === 'exclusive' ? 'A holds an exclusive transaction.'
    : v.a ? 'A holds the writer reservation.' : 'A is idle.';
  const b = v.pending !== undefined ? `B still has a write transaction with ${v.pending} pending.` : 'B is idle.';
  const path = v.checkpoint === 'limited' ? ' A’s older view holds back the one logged frame.'
    : v.checkpoint === 'complete' ? ' A’s fresh read transaction has ended. The one logged frame was copied to the main file.'
    : v.promotionBlocked ? ' A cannot write from the view it kept across B’s commit.' : '';
  const frame = v.checkpoint ? ' A WAL frame records one version of a database page.' : '';
  return `Committed counter is ${v.n}. ${a} ${b}${path}${frame}`;
}

class ConnectionViews extends HTMLElement {
  #listeners;
  #ui;
  #mode;
  #shown; // Current acknowledged boundary, including when a new input is pending.
  #revealed; // End of the contiguous revealed prefix.
  #asking;
  #picks;

  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
  }

  connectedCallback() {
    if (this.#listeners) return;
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; color: #132e46; font: 1rem/1.45 system-ui, sans-serif; }
        *, *::before, *::after { box-sizing: border-box; }
        section { background: #f7fafc; border: 1px solid #b9c9d6; border-radius: 12px; padding: 12px; overflow-wrap: anywhere; }
        h3, p { margin: 0 0 .6rem; }
        h3 { font-size: 1.22rem; }
        .meta, .state { color: #425b70; }
        label { display: block; font-weight: 600; }
        select, button { font: inherit; min-height: 44px; min-width: 44px; color: #132e46; background: white; border: 1px solid #425b70; border-radius: 6px; }
        select { display: block; width: 100%; margin: .25rem 0 .65rem; padding: .35rem; }
        #prompt[hidden] { display: none; }
        #prediction { margin: .5rem 0 .8rem; }
        button { padding: .3rem .6rem; }
        button:disabled { color: #425b70; border-style: dashed; background: #eef3f7; }
        :focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
        .controls { display: flex; flex-wrap: wrap; gap: .45rem; }
        code, pre { font-family: ui-monospace, monospace; }
        pre { margin: 0 0 .6rem; white-space: pre-wrap; overflow-wrap: anywhere; font-size: .95rem; }
        svg { display: block; width: 100%; max-width: 410px; height: auto; margin: .4rem auto; }
        svg text { fill: #132e46; font: 16px system-ui, sans-serif; text-anchor: middle; }
        svg .strong { font-weight: 700; }
        svg .literal { font-family: ui-monospace, monospace; }
        svg .observed { fill: #175797; }
        .lane, .plain { fill: white; stroke: #425b70; }
        .scope { fill: #d8f3ed; stroke: #00685e; stroke-width: 1.6; }
        .current { fill: #e2efff; stroke: #175797; }
        .prior { fill: white; stroke: #175797; stroke-dasharray: 4 3; }
        .blocked { fill: #ffebdf; stroke: #963619; }
        .link, .stop-line, .stop-bar { fill: none; stroke: #132e46; stroke-width: 2; }
        .stop-line, .stop-bar { stroke: #963619; }
        .stop-line { stroke-dasharray: 4 2; }
        .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
      </style>
      <section aria-labelledby="title">
        <h3 id="title">Connection views</h3>
        <p class="meta">Lessons 030 and 031 · Historical Linux/ARM64 SQLite 3.49.2 shell</p>
        <p>Predict each new group, then reveal its acknowledgment. Use Back and Next to review groups you’ve already revealed. Follow the view link into A’s transaction. The drawing derives state from SQL and shell results. It does not measure locks.</p>
        <label>Schedule
          <select id="mode"><option value="DELETE">DELETE · 030</option><option value="WAL">WAL · 031</option></select>
        </label>
        <p id="position" class="meta"></p>
        <svg aria-hidden="true" focusable="false" viewBox="0 0 320 200"></svg>
        <p class="state" id="state"></p>
        <p id="input"></p>
        <pre id="sql"></pre>
        <label id="prompt"><span id="question"></span>
          <select id="prediction" aria-describedby="input sql"></select>
        </label>
        <p><span id="boundary"></span> <code id="ack"></code> <span id="result"></span></p>
        <p id="feedback"></p>
        <div class="controls">
          <button type="button" id="back">Back</button>
          <button type="button" id="reveal">Reveal</button>
          <button type="button" id="next">Next</button>
          <button type="button" id="reset">Reset</button>
        </div>
        <div class="sr" id="status" aria-live="polite" aria-atomic="true"></div>
      </section>`;
    const root = this.shadowRoot;
    this.#ui = Object.fromEntries([
      'mode', 'position', 'state', 'boundary', 'ack', 'result', 'input', 'sql', 'prompt', 'question',
      'prediction', 'feedback', 'back', 'reveal', 'next', 'reset', 'status',
    ].map(id => [id, root.getElementById(id)]));
    this.#ui.svg = root.querySelector('svg');
    this.#listeners = new AbortController();
    const { signal } = this.#listeners;
    root.querySelector('.controls').addEventListener('keydown', event => {
      if (event.key === 'Enter' && event.repeat) event.preventDefault();
    }, { signal });
    for (const [key, type, act] of [
      ['mode', 'change', () => this.#start(this.#ui.mode.value, true)],
      ['prediction', 'change', () => this.#predict()],
      ['back', 'click', event => this.#back(event)],
      ['reveal', 'click', () => this.#reveal()],
      ['next', 'click', event => this.#next(event)],
      ['reset', 'click', () => this.#start('DELETE', true)],
    ]) this.#ui[key].addEventListener(type, act, { signal });
    this.#start('DELETE');
  }

  disconnectedCallback() {
    this.#listeners?.abort();
    this.#listeners = this.#ui = this.#picks = this.#mode = this.#shown = this.#revealed = this.#asking = undefined;
    this.shadowRoot.replaceChildren();
  }

  get #steps() { return schedules[this.#mode]; }
  get #index() { return this.#asking ? this.#shown : this.#shown - 1; }

  #start(mode, announce = false) {
    this.#mode = mode;
    this.#ui.mode.value = mode;
    this.#shown = this.#revealed = 0;
    this.#asking = true;
    this.#picks = Array(this.#steps.length).fill('');
    this.#render();
    this.#ui.status.textContent = announce ? `${mode} ready. Predict step 1.` : '';
  }

  #predict() {
    const group = this.#steps[this.#index];
    if (!group) return;
    const pick = this.#ui.prediction.value;
    this.#picks[this.#index] = pick;
    this.#updateFeedback();
    const choice = group.choices[pick];
    this.#ui.status.textContent = this.#asking
      ? (choice ? `${choice}. Reveal is ready.` : `Choose a prediction for step ${this.#index + 1}.`)
      : `${choice}. ${Number(pick) === group.correct ? 'Matches the record.' : 'Differs from the record.'}`;
  }

  #announceReview(verb) {
    const group = this.#steps[this.#index];
    const checkpoint = group.view.checkpoint;
    const outcome = checkpoint === 'limited' ? 'FULL returned a row. One logged frame, none checkpointed.'
      : checkpoint === 'complete' ? 'FULL returned a row. The logged frame was checkpointed.' : group.result;
    const end = this.#shown === this.#steps.length ? ' Schedule complete.' : '';
    this.#ui.status.textContent = `${verb} step ${this.#shown}. ${outcome}${end}`;
  }

  #reveal() {
    if (this.#ui.reveal.disabled) return;
    this.#shown++;
    this.#revealed = this.#shown;
    this.#asking = false;
    this.#render();
    this.#ui.feedback.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
    this.#ui.prediction.focus();
    this.#announceReview('Revealed');
  }

  #next(event) {
    if (event.detail > 1 || this.#ui.next.disabled) return;
    this.#asking = this.#shown === this.#revealed;
    if (!this.#asking) this.#shown++;
    this.#render();
    if (this.#ui.next.disabled) this.#ui.prediction.focus();
    else this.#ui.next.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
    if (this.#asking) {
      this.#ui.status.textContent = this.#picks[this.#index]
        ? `Prediction saved for step ${this.#index + 1}. Reveal is ready.` : `Predict step ${this.#index + 1}.`;
    } else {
      this.#announceReview('Reviewing');
    }
  }

  #back(event) {
    if (event.detail > 1 || this.#ui.back.disabled) return;
    if (!this.#asking) this.#shown--;
    this.#asking = false;
    this.#render();
    if (this.#shown) {
      this.#announceReview('Reviewing');
    } else {
      this.#ui.next.focus();
      this.#ui.status.textContent = 'Back at readiness. Next reviews step 1.';
    }
  }

  #updateFeedback() {
    const u = this.#ui;
    const group = this.#steps[this.#index];
    const pick = this.#picks[this.#index];
    u.reveal.disabled = !this.#asking || !pick;
    u.next.disabled = this.#asking || this.#shown === this.#steps.length;
    if (this.#asking || !group) {
      u.feedback.textContent = '';
      return;
    }
    const response = Number(pick) === group.correct ? 'Matches the record.'
      : group.view.checkpoint && pick === '2' ? 'You predicted an error. The PRAGMA returned all three fields.'
      : `The record shows “${group.choices[group.correct]}”.`;
    u.feedback.textContent = `${response} ${group.reason}`;
  }

  #render() {
    const u = this.#ui;
    const group = this.#steps[this.#index];
    const last = this.#steps[this.#shown - 1];
    const view = last?.view || { n: 0 };
    const count = this.#steps.length;
    u.position.textContent = this.#asking
      ? `${this.#shown ? `After step ${this.#shown}` : 'Ready · Step 0'} · Predict step ${this.#index + 1} of ${count}`
      : this.#shown ? `Step ${this.#shown} of ${count} · ${this.#shown === count ? 'Schedule complete' : 'Review or continue'}`
      : 'Ready · Step 0 · Next reviews step 1';
    const height = view.checkpoint ? 343 : view.promotionBlocked ? 283 : view.cue ? 244 : 200;
    u.svg.setAttribute('viewBox', `0 0 320 ${height}`);
    u.svg.innerHTML = diagram(view);
    u.state.textContent = `Derived state. ${describe(view)}`;
    u.boundary.textContent = this.#asking || !last ? 'Current boundary ·' : 'Acknowledgment ·';
    u.ack.textContent = last?.ack || 'session-ready';
    u.result.textContent = last?.result || (this.#mode === 'DELETE'
      ? 'Both connections reported delete and acknowledged readiness.'
      : 'Both connections reported wal and wal_autocheckpoint 0, then acknowledged readiness.');
    u.input.hidden = u.sql.hidden = u.prompt.hidden = !group;
    u.input.textContent = group ? `${this.#asking ? 'Next input' : 'Reviewed input'} · ${group.input}` : '';
    u.sql.textContent = group?.sql || '';
    u.question.textContent = !group ? '' : this.#asking ? group.question : `Revise step ${this.#shown} · ${group.question}`;
    u.prediction.replaceChildren();
    if (group) {
      for (const [i, text] of ['', ...group.choices].entries()) {
        const option = this.ownerDocument.createElement('option');
        option.value = i ? String(i - 1) : '';
        option.textContent = text || 'Choose a prediction';
        option.disabled = !i;
        u.prediction.append(option);
      }
      u.prediction.value = this.#picks[this.#index];
    }
    u.back.disabled = !this.#shown;
    this.#updateFeedback();
  }
}

const tag = 'sqlite-lab-connection-views';
const revision = 'sqlite.connection-views@89d8502397bc80b6cbabc7b89196d38721806e061f3b7acdb8b1c563687465ee';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  Object.defineProperty(ConnectionViews, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, ConnectionViews);
}
