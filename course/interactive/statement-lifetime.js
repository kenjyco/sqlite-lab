class StatementLifetime extends HTMLElement {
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
    let step = 0; // End-of-call state currently on screen.
    let revealedThrough = 0;
    let predicting = true;
    const choices = [];
    const text = "TEXT O'Reilly";
    const integer = 'INTEGER 7';
    const nil = 'SQL NULL';
    const empty = ['No statement', '', 'No connection has been opened.'];
    const promptFor = n => (n <= 6 ? 'Recall' : 'Predict') + ' call ' + n;

    // Each entry pairs a question with the state after that call.
    const calls = [
      ['sqlite3_open_v2', 'What will the caller own after a successful open?',
        ['A statement only', 'A connection only', 'Both handles'], 1,
        'Open acquires a connection. The statement needs a separate prepare call.',
        ['No statement', '', 'The caller acquires db for :memory:. Extension loading stays disabled.']],
      ['sqlite3_prepare_v2', 'After preparing the one-parameter SELECT, what will be available?',
        ['A current row', 'A slot bound to 7', 'An unbound slot'], 2,
        'Preparing builds the program without binding a value or running the program.',
        ['Prepared', nil, 'The caller acquires stmt. The tail points to the terminating NUL and there is no more SQL.']],
      ['sqlite3_bind_text', "Who will hold the O'Reilly bytes after binding with SQLITE_TRANSIENT?",
        ['Caller and SQLite', 'Caller only', 'SQLite only'], 0,
        'The caller keeps the original bytes and SQLite makes its own copy.',
        ['Prepared', text, 'The caller keeps the input buffer. SQLITE_TRANSIENT gives SQLite its own binding copy before return. No row is current.']],
      ['sqlite3_step', 'What access will the first step give the caller?',
        ['An owned result string', 'No current row', 'A borrowed text result'], 2,
        'This SELECT reaches its row on the first step. SQLite still owns the result text.',
        ['ROW', text, "Column 0 is TEXT O'Reilly. Read or copy SQLite’s borrowed text while this ROW is current, before another step, reset or finalize. A representation conversion can invalidate it sooner. Never free that pointer."]],
      ['sqlite3_step', 'What will still be usable after the next step?',
        ['The binding and pointer', 'The binding only', 'Neither'], 1,
        'DONE ends access to the row. The copied input still belongs to the parameter slot.',
        ['DONE', text, 'The borrowed text is no longer usable and there is no current row to access. Slot 1 still holds the copied input.']],
      ['sqlite3_reset', 'What will reset do to execution and slot 1?',
        ['Rewind and keep TEXT', 'Rewind and set NULL', 'Keep DONE and keep TEXT'], 0,
        'Reset rewinds the program and keeps the TEXT binding.',
        ['Rewound', text, 'The statement is ready to run again with its TEXT binding intact. The earlier row is still unavailable.']],
      ['sqlite3_bind_int', 'How will binding integer 7 affect slot 1 and the result?',
        ['Set 7 and produce a row', 'Leave TEXT in the slot', 'Set 7 without a row'], 2,
        'A rebind changes the parameter. Only stepping can make the result current here.',
        ['Rewound', integer, 'INTEGER 7 replaces the TEXT binding. The statement has not stepped since reset.']],
      ['sqlite3_step', 'What can the caller read from column 0 on this step?',
        ['INTEGER 7', "TEXT O'Reilly", 'No current row'], 0,
        'The SELECT returns the INTEGER 7 now bound in slot 1.',
        ['ROW', integer, 'Column 0 is INTEGER 7. Read the scalar while this row is current. A scalar copied into caller storage is not a borrowed text pointer.']],
      ['sqlite3_step', 'If 7 was copied into caller storage during ROW, what will still be usable after this step?',
        ['The copy and the old row', 'The copy, not the old row', 'The old row, not the copy'], 1,
        'A caller’s scalar copy has its own lifetime. Stepping past ROW ends access to the current column.',
        ['DONE', integer, 'The INTEGER row is no longer current. Any scalar copy already in caller storage remains usable. Slot 1 also keeps 7.']],
      ['sqlite3_reset', 'What will slot 1 hold after reset?',
        ["TEXT O'Reilly", 'SQL NULL', 'INTEGER 7'], 2,
        'Reset keeps the latest binding, INTEGER 7.',
        ['Rewound', integer, 'Execution is ready again and the INTEGER binding remains. There is no current row.']],
      ['sqlite3_clear_bindings', 'What will happen to slot 1 and the statement?',
        ['Set NULL and keep stmt', 'Keep 7 and keep stmt', 'Remove the statement'], 0,
        'The slot becomes SQL NULL and the statement stays rewound.',
        ['Rewound', nil, 'All bindings become SQL NULL. Clearing neither rewinds nor destroys the statement.']],
      ['sqlite3_step', 'What kind of result will this step give with slot 1 cleared?',
        ['DONE with no row', 'ROW with SQL NULL', 'ROW with text “NULL”'], 1,
        'SELECT ?1 returns the slot value in a row even when that value is SQL NULL.',
        ['ROW', nil, 'Column 0 holds SQL NULL. There is a current row, but no borrowed text pointer for SQL NULL.']],
      ['sqlite3_step', 'What will the next step leave after the SQL NULL row?',
        ['A current SQL NULL row', 'No statement', 'DONE and slot 1 still NULL'], 2,
        'The step reaches DONE and the slot still holds SQL NULL.',
        ['DONE', nil, 'The result is exhausted and no column is current. The statement and its SQL NULL binding remain.']],
      ['sqlite3_finalize', 'Which owned handle will still be live after finalize?',
        ['db only', 'stmt only', 'Neither handle'], 0,
        'Finalize releases the statement. The connection stays live until close.',
        ['No statement', '', 'The caller releases stmt exactly once. Its slot is gone, but db is still owned.']],
      ['sqlite3_close', 'What will remain live after close, with the statement already finalized?',
        ['The connection', 'Neither handle', 'The statement'], 1,
        'Finalize already released the statement. Close releases the last handle.',
        ['No statement', '', 'The caller releases db and the in-memory database is discarded. There are no live handles.']]
    ];

    root.innerHTML = `
      <style>
        :host { display: block; color: #132e46; font: 1rem/1.45 system-ui, sans-serif; }
        *, *::before, *::after { box-sizing: border-box; }
        section { background: #f7fafc; border: 1px solid #425b70; border-radius: 12px; padding: clamp(10px, 3%, 18px); }
        h3, p { margin: 0 0 .55rem; overflow-wrap: anywhere; }
        h3 { font-size: 1.25rem; }
        .cue { color: #425b70; }
        svg { display: block; width: 100%; max-width: 400px; height: auto; margin: .45rem auto; }
        svg text { font: 16px system-ui, sans-serif; fill: #132e46; }
        svg .number, svg .value, code { font-family: ui-monospace, monospace; }
        svg .slot-label { font-size: 15px; }
        code { display: inline-block; max-width: 100%; }
        svg .axis { stroke: #425b70; }
        svg .current { stroke: #425b70; stroke-dasharray: 2 4; }
        svg .owned { fill: #00685e; stroke: #00685e; }
        svg .borrowed { fill: #e2efff; stroke: #175797; }
        svg .end { stroke: #963619; stroke-width: 2; }
        svg .slot { fill: #d8f3ed; stroke: #00685e; }
        svg .result { fill: #e2efff; stroke: #175797; }
        svg .arrow { stroke: #132e46; stroke-width: 2; }
        label { display: block; font-weight: 600; }
        select, button { min-width: 44px; min-height: 44px; font: inherit; color: #132e46;
          background: #fff; border: 1px solid #425b70; border-radius: 6px; padding: .35rem .55rem; }
        select { display: block; width: 100%; margin-top: .35rem; }
        button { flex: 1 1 64px; }
        button:disabled { color: #425b70; background: #e8eef4; border-style: dashed; }
        :focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
        .controls { display: flex; flex-wrap: wrap; gap: 8px; margin-top: .65rem; }
        .reset { flex-basis: 112px; }
        .restart-note { margin: .55rem 0 0; }
        .feedback { margin: .55rem 0 0; }
        .feedback[data-wrong] { border-inline-start: 3px solid #963619; padding: .35rem .5rem; background: #ffebdf; }
        .status { position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); }
      </style>
      <section aria-label="Statement lifetime review and prediction">
        <p class="cue"></p>
        <h3>Statement lifetime</h3>
        <p>Recall the worked example for calls 1–6. Then predict calls 7–15. Choose an answer, reveal the documented result and revise your choice. No SQLite calls are executed.</p>
        <svg viewBox="0 0 320 164" aria-hidden="true"></svg>
        <p><strong class="return"></strong></p>
        <p class="resources"></p>
        <p class="details"></p>
        <div class="prediction">
          <p><span class="mode"></span> <code></code></p>
          <label><span></span><select></select></label>
          <p class="feedback" hidden></p>
        </div>
        <div class="controls">
          <button type="button" class="back">Back</button>
          <button type="button" class="reveal">Reveal</button>
          <button type="button" class="next">Next</button>
          <button type="button" class="reset">Restart trace</button>
        </div>
        <p class="cue restart-note">Restart trace returns to call 0. It does not represent a <code>sqlite3_reset</code> call.</p>
        <p class="status" role="status" aria-live="polite" aria-atomic="true"></p>
      </section>`;

    const $ = selector => root.querySelector(selector);
    const cue = $('.cue');
    const diagram = $('svg');
    const outcome = $('.return');
    const resources = $('.resources');
    const details = $('.details');
    const prediction = $('.prediction');
    const mode = $('.mode');
    const operation = $('.prediction code');
    const question = $('label span');
    const select = $('select');
    const back = $('.back');
    const reveal = $('.reveal');
    const next = $('.next');
    const reset = $('.reset');
    const feedback = $('.feedback');
    const status = $('.status');
    const x = n => 22 + 18 * n;

    function lifetime(label, acquired, ended, y, borrowed = false) {
      const appearance = borrowed ? 'borrowed' : 'owned';
      let bar = `<text x="14" y="${y - 9}">${label}</text>`;
      if (step < acquired) return bar;
      const stop = x(Math.min(step, ended));
      bar += `<path class="${appearance}" d="M${x(acquired)} ${y}H${stop}" stroke-width="5" ${borrowed ? 'stroke-dasharray="4 3"' : ''}/>
        <circle class="${appearance}" cx="${x(acquired)}" cy="${y}" r="4" stroke-width="2"/>`;
      if (step >= ended) {
        bar += `<path class="end" d="M${stop - 4} ${y - 4}l8 8m0 -8l-8 8"/>`;
      } else if (step > acquired) {
        bar += `<path class="${appearance}" d="M${stop} ${y - 4}v8" stroke-width="2"/>`;
      }
      return bar;
    }

    function boxes(phase, slot, value) {
      if (!slot) return '';
      const intoSlot = step === 3 || step === 7 || step === 11;
      const row = phase === 'ROW';
      const right = row ? ['Column 0', value]
        : step === 3 ? ['Caller input', "O'Reilly"]
        : step === 7 ? ['Bind integer', '7']
        : step === 11 ? ['Clear bindings', 'All slots'] : null;
      const type = slot === text ? 'TEXT' : slot === integer ? 'INTEGER' : '';
      return `<text x="14" y="178">Execution · ${row ? 'current ROW' : phase}</text>
        <rect class="slot" x="13" y="190" width="132" height="57" rx="6"/>
        <text x="79" y="212" class="slot-label" text-anchor="middle">Slot 1${type ? ` · ${type}` : ''}</text>
        <text x="79" y="234" class="value" text-anchor="middle">${value}</text>
        ${right ? `<rect class="result" x="175" y="190" width="132" height="57" rx="6"/>
          <text x="241" y="212" text-anchor="middle">${right[0]}</text>
          <text x="241" y="234" class="value" text-anchor="middle">${right[1]}</text>
          <path class="arrow" d="${intoSlot ? 'M170 218H151l6 -4m-6 4l6 4' : 'M150 218H169l-6 -4m6 4l-6 4'}" fill="none"/>` : ''}`;
    }

    function render() {
      const completed = calls[step - 1];
      const [phase, slot, note] = completed ? completed[5] : empty;
      const db = step === 0 ? 'db · not opened' : step < 15 ? 'db · owned' : 'db · released';
      const stmt = step < 2 ? 'stmt · not prepared' : step < 14 ? 'stmt · owned' : 'stmt · released';
      const borrowed = step < 4 ? 'no pointer' : step === 4 ? 'ROW window' : 'invalidated';
      const value = slot === text ? "O'Reilly" : slot === integer ? '7' : slot;
      cue.textContent = `038 · Documentary · Call ${step} of 15`;
      diagram.setAttribute('viewBox', slot ? '0 0 320 257' : '0 0 320 154');
      // Only inspected calls and their visible spans are added to the drawing.
      diagram.innerHTML = `<path class="axis" d="M${x(0)} 24H${x(step)}"/>
        ${Array.from({ length: step + 1 }, (_, n) => `<path class="axis" d="M${x(n)} 21v6"/>`).join('')}
        ${step > 0 ? `<path class="current" d="M${x(step)} 53V66 M${x(step)} 95V108 M${x(step)} 137V150"/>` : ''}
        ${step > 1 ? `<text x="${x(0)}" y="17" class="number" text-anchor="middle">0</text>` : ''}
        <text x="${x(step)}" y="17" class="number" text-anchor="middle">${step}</text>
        ${lifetime(db, 1, 15, 58)}${lifetime(stmt, 2, 14, 100)}
        ${lifetime(`Borrowed text · ${borrowed}`, 4, 5, 142, true)}
        ${boxes(phase, slot, value)}`;
      const code = phase === 'ROW' ? 'SQLITE_ROW (100)' : phase === 'DONE' ? 'SQLITE_DONE (101)' : 'SQLITE_OK (0)';
      outcome.textContent = completed ? `${completed[0]} · ${code}` : 'Before any call';
      resources.textContent = `${db}. ${stmt}. ${phase}. ${slot ? `Slot 1 holds ${slot}.` : 'No slot.'} Borrowed text · ${borrowed}.`;
      details.textContent = note;

      const callNumber = predicting ? step + 1 : step;
      const call = calls[callNumber - 1];
      const choice = choices[callNumber];
      const action = predicting ? promptFor(callNumber) : 'Review call ' + callNumber;
      mode.textContent = call ? action : '';
      operation.textContent = predicting ? call[0] : '';
      question.textContent = call ? call[1] : '';
      prediction.hidden = !call;
      if (call) {
        const prompt = new Option('Choose an answer', '');
        prompt.disabled = true;
        select.replaceChildren(prompt, ...call[2].map((label, index) => new Option(label, String(index))));
        select.value = choice ?? '';
      } else {
        select.replaceChildren();
      }
      back.disabled = step === 0;
      reveal.disabled = !predicting || choice === undefined;
      next.disabled = predicting || step === calls.length;
      return showFeedback();
    }

    function showFeedback() {
      const call = !predicting && step > 0 ? calls[step - 1] : null;
      const wrong = call && Number(choices[step]) !== call[3];
      const verdict = call ? (wrong ? 'Your answer differs.' : 'Your answer matches.') : '';
      feedback.toggleAttribute('data-wrong', Boolean(wrong));
      feedback.textContent = call ? `${verdict} ${call[4]}` : '';
      feedback.hidden = !call;
      return verdict;
    }

    function announceReview() {
      status.textContent = step === 0 ? 'Back to call 0. No calls shown.'
        : `Reviewing call ${step}. ${outcome.textContent}.`;
    }

    $('.controls').addEventListener('keydown', event => {
      if (event.key === 'Enter' && event.repeat) event.preventDefault();
    }, { signal });
    select.addEventListener('change', () => {
      const callNumber = predicting ? step + 1 : step;
      const call = calls[callNumber - 1];
      if (!call || call[2][select.value] === undefined) return;
      const firstChoice = choices[callNumber] === undefined;
      choices[callNumber] = select.value;
      if (predicting) {
        reveal.disabled = false;
        if (firstChoice) status.textContent = `Call ${callNumber} is ready to reveal.`;
      } else {
        status.textContent = showFeedback();
      }
    }, { signal });
    reveal.addEventListener('click', () => {
      if (!predicting || step !== revealedThrough || step >= calls.length || choices[step + 1] === undefined) return;
      step += 1;
      revealedThrough = step;
      predicting = false;
      const verdict = render();
      feedback.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
      select.focus();
      const complete = step === calls.length ? ' Trace complete.' : '';
      status.textContent = `Call ${step}. ${outcome.textContent}. ${verdict}${complete}`;
    }, { signal });
    next.addEventListener('click', event => {
      if (event.detail > 1 || predicting || step >= calls.length) return;
      if (step < revealedThrough) {
        step += 1;
        render();
        if (next.disabled) select.focus();
        announceReview();
      } else {
        predicting = true;
        render();
        select.focus();
        status.textContent = promptFor(step + 1) + '.';
      }
    }, { signal });
    back.addEventListener('click', event => {
      if (event.detail > 1 || step === 0) return;
      // A pending call follows the end-of-call state already on screen.
      if (!predicting) step -= 1;
      predicting = false;
      render();
      if (back.disabled) next.focus();
      announceReview();
    }, { signal });
    reset.addEventListener('click', () => {
      step = 0;
      revealedThrough = 0;
      predicting = true;
      choices.length = 0;
      render();
      status.textContent = 'Trace restarted at call 0.';
    }, { signal });
    render();
  }

  disconnectedCallback() {
    this.#listeners?.abort();
    this.#listeners = undefined;
    this.shadowRoot.replaceChildren();
  }
}

const tag = 'sqlite-lab-statement-lifetime';
const revision = 'sqlite.statement-lifetime@d4a1ad604f71c215ce78f7e0d1adfb052a9f9393e2cea4a424cf9b3b2d439477';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  Object.defineProperty(StatementLifetime, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, StatementLifetime);
}

export {};
