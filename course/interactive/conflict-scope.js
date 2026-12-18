const tag = 'sqlite-lab-conflict-scope';

const revision = 'sqlite.conflict-scope@c1beef045ffa034465b30184694f0b471821b6886571045ca3f5d1e46ec4fab7';
const registered = customElements.get(tag);
if (registered) {
  const mark = Object.getOwnPropertyDescriptor(registered, 'sqliteLabRevision');
  if (mark?.value !== revision || mark.configurable || mark.writable) {
    throw new Error('Conflicting definition for ' + tag);
  }
} else {
  const ConflictScope = class extends HTMLElement {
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
      root.innerHTML = `
        <style>
          :host { display: block; color: #132e46; font: 1rem/1.5 system-ui, sans-serif; }
          * { box-sizing: border-box; }
          [hidden] { display: none !important; }
          section { padding: 14px; background: #f7fafc; border: 1px solid #425b70; border-radius: 12px; }
          h2, h3, p { margin: 0; }
          h2 { font-size: 1.25rem; }
          h3 { font-size: 1rem; }
          .cue { color: #425b70; font-size: .875rem; }
          .layout { display: flex; flex-wrap: wrap; gap: 12px; align-items: start; margin: 12px 0; }
          .drawing { flex: 1 1 280px; min-width: 0; max-width: 360px; }
          .notes { flex: 1 1 220px; min-width: 0; overflow-wrap: anywhere; }
          svg { display: block; width: 100%; height: auto; background: #fff; border-radius: 8px; }
          svg text { fill: #132e46; font: 15px system-ui, sans-serif; }
          svg .row { font: 15px ui-monospace, monospace; text-anchor: middle; }
          .box { fill: #fff; stroke: #425b70; }
          .tx { fill: #e2efff; stroke: #175797; stroke-width: 1.5; }
          .insert, .proposal { fill: #fff; stroke: #425b70; stroke-dasharray: 4 3; }
          .pending { fill: #d8f3ed; stroke: #00685e; }
          .blocked { fill: #ffebdf; stroke: #963619; stroke-dasharray: 3 2; }
          .link { fill: none; stroke: #963619; stroke-width: 1.5; stroke-linejoin: round; }
          label { display: block; margin-top: 10px; font-weight: 600; }
          select, button { font: inherit; color: #132e46; background: #fff; border: 1px solid #425b70;
            border-radius: 6px; min-height: 44px; min-width: 44px; padding: 5px 8px; }
          select { display: block; width: 100%; max-width: 22rem; margin-top: 6px; }
          button:disabled { background: #eaf0f4; color: #425b70; border-style: dashed; }
          :is(button, select):focus-visible { outline: 3px solid #175797; outline-offset: 2px; }
          nav { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
          .notes p, .feedback { margin-top: 6px; }
          .diagnostic { margin-top: 12px; overflow-wrap: anywhere; }
          .sr { position: absolute; width: 1px; height: 1px; overflow: hidden;
            clip-path: inset(50%); white-space: nowrap; }
        </style>
        <section aria-label="Conflict scope prediction">
          <p class="cue">Lesson 019</p>
          <h2>How far does SQLite undo work?</h2>
          <label>Conflict action
            <select class="case">
              <option value="abort">ABORT (default)</option>
              <option value="fail">FAIL</option>
              <option value="rollback">ROLLBACK</option>
            </select>
          </label>
          <label class="guess">What will the conflict undo?
            <select class="prediction">
              <option value="">Choose a boundary</option>
              <option value="statement">Changes from this insert</option>
              <option value="transaction">The whole transaction</option>
              <option value="neither">None of the changes so far</option>
            </select>
          </label>
          <nav aria-label="Trace steps">
            <button type="button" class="back">Back</button>
            <button type="button" class="next">Next</button>
            <button type="button" class="reset">Reset</button>
          </nav>
          <p class="diagnostic" hidden><code></code></p>
          <p class="feedback" hidden></p>
          <div class="layout">
            <div class="drawing">
              <svg viewBox="0 0 288 216" aria-hidden="true" focusable="false"></svg>
            </div>
            <div class="notes">
              <p class="cue step"></p>
              <h3></h3>
              <p class="detail"></p>
              <p class="cue transition" hidden></p>
            </div>
          </div>
          <p class="sr" role="status" aria-live="polite" aria-atomic="true"></p>
        </section>`;

      const find = selector => root.querySelector(selector);
      const action = find('.case');
      const prediction = find('.prediction');
      const back = find('.back');
      const next = find('.next');
      const reset = find('.reset');
      const status = find('[role="status"]');
      const notes = {
        step: find('.step'), heading: find('h3'), detail: find('.detail'),
        diagnostic: find('.diagnostic'), code: find('.diagnostic code'),
        transition: find('.transition'), guess: find('.guess'), feedback: find('.feedback')
      };
      const diagram = find('svg');
      let step = 0;
      let started = false;

      // The draw helpers receive only fixed coordinates, labels and row ids.
      const rect = (x, y, w, h, cls) =>
        `<rect class="${cls}" x="${x}" y="${y}" width="${w}" height="${h}" rx="6"/>`;
      const text = (x, y, label, cls = '') => `<text class="${cls}" x="${x}" y="${y}">${label}</text>`;
      const row = (id, x, y, cls, w = 58) => {
        const shape = cls === 'blocked'
          ? `<path class="blocked" d="M${x + 5} ${y}h${w - 10}l5 5v18l-5 5h-${w - 10}l-5-5v-18z"/>`
          : rect(x, y, w, 28, cls);
        return shape + text(x + w / 2, y + 19, `${id} · ${' abca'[id]}`, 'row');
      };

      function draw(pending) {
        let picture = text(18, 45, 'Fixture before BEGIN') + row(1, 192, 25, 'box');
        if (step === 1 || step === 2) {
          picture += rect(8, 77, 272, 104, 'tx') + text(20, 99, 'Open transaction') +
            text(20, 124, 'Earlier') + row(2, 20, 133, 'pending');
        }
        if (step === 2) {
          picture += rect(105, 107, 156, 62, 'insert') + text(116, 126, 'One insert proposes') +
            row(3, 115, 133, 'proposal') + row(4, 190, 133, 'blocked') + text(173, 70, 'Same code a') +
            '<path class="link" d="M248 147H269V39H255"/><path fill="#963619" d="M255 39l7-4v8z"/>';
        }
        if (step >= 3) {
          picture += pending.length
            ? rect(8, 67, 272, 68, 'tx') + text(20, 89, 'Open transaction · pending')
              + pending.map((id, i) => row(id, 20 + 68 * i, 97, 'pending')).join('')
            : text(20, 89, 'Transaction ended');
          picture += text(18, 158, step === 3 ? 'Not in SELECT' : 'Absent') +
            [2, 3, 4].filter(id => !pending.includes(id)).map(id => row(id, 20 + (id - 2) * 84, 172, 'blocked', 72)).join('');
        }
        diagram.innerHTML = picture;
      }

      const uniqueError = 'Runtime error near line 3: UNIQUE constraint failed: stamps.code (19)';

      function render(announce = false) {
        const policy = action.value;
        const pick = prediction.value;
        const last = policy === 'rollback' ? 3 : 4;
        let heading, detail, message, pending = [];
        let feedback = '', transition = '';
        if (step === 0) {
          heading = 'Load the fixture';
          detail = 'On this fresh connection, the fixture holds id 1 with code a before BEGIN. After BEGIN, a separate insert adds id 2. Then one insert proposes ids 3 and 4, with id 4 repeating code a.';
          transition = 'Which outline should contain the separate insert of id 2?';
          message = `${action.selectedOptions[0].textContent}. ${detail}`;
        } else if (step === 1) {
          heading = 'Add the earlier row';
          detail = 'BEGIN opens the transaction. A separate insert puts id 2 with code b inside it. That row is pending.';
          transition = 'Where do the next two proposals belong relative to id 2?';
          message = 'Id 2 is pending inside the transaction.';
        } else if (step === 2) {
          heading = 'Find the collision';
          detail = 'Id 2 with code b is pending in the transaction, outside the new insert. In that transaction, one insert proposes id 3 with code c, then id 4 with code a. The arrow points from id 4 to fixture id 1 because id 4 repeats its unique code a.';
          transition = 'Which ids would the SELECT find if your boundary prediction holds?';
          message = 'Id 4 repeats the unique code on id 1.';
        } else if (step === 3) {
          heading = 'Recorded SELECT';
          let read;
          if (policy === 'abort') {
            pending = [2];
            detail = 'The read finds (1, a) and (2, b). ABORT backs out the failing insert, including id 3. The transaction stays open with id 2 pending.';
            read = 'The recorded SELECT found ids 1 and 2, with id 2 still pending.';
            feedback = {
              statement: 'Your prediction fits. ABORT undid the change for id 3 and left id 2 pending.',
              transaction: 'Id 2 was still pending after ABORT. A whole-transaction rollback would have removed it.',
              neither: 'Id 3 was missing after ABORT. Keeping the changes so far would have left it visible.'
            }[pick];
          } else if (policy === 'fail') {
            pending = [2, 3];
            detail = 'The read finds (1, a), (2, b) and (3, c). FAIL rejects id 4 and keeps the earlier insertion of id 3 from that same statement. Ids 2 and 3 are pending in the open transaction.';
            read = 'The recorded SELECT found ids 1, 2 and 3, with ids 2 and 3 still pending.';
            feedback = {
              statement: 'FAIL kept id 3. Undoing the insert would have removed it.',
              transaction: 'FAIL left id 2 pending. Undoing the whole transaction would have removed it.',
              neither: 'Your prediction fits. Ids 2 and 3 were both still pending after FAIL.'
            }[pick];
          } else {
            detail = 'The read finds only (1, a). The conflict rolls back the whole transaction and ends it. The earlier id 2 and the change for id 3 are both undone. The file ends at the read.';
            read = 'The recorded SELECT found only id 1. The transaction had ended.';
            feedback = {
              statement: 'ROLLBACK removed id 2 as well. Undoing just the insert would have left id 2 pending.',
              transaction: 'Your prediction fits. ROLLBACK removed id 2 as well and ended the transaction.',
              neither: 'ROLLBACK removed both id 2 and id 3. Keeping the changes so far would have left both visible.'
            }[pick];
          }
          if (step < last) transition = 'Which rows will the later plain ROLLBACK discard?';
          message = `${uniqueError}. ${read} ${feedback}`;
        } else {
          heading = 'After the later ROLLBACK';
          const discarded = policy === 'abort' ? 'pending id 2' : 'pending ids 2 and 3';
          detail = `The file explicitly rolls back after the SELECT. The transaction ends and discards ${discarded}. The diagram shows the inferred state on that connection, with only fixture id 1 remaining. There was no later read.`;
          message = 'Inferred state after explicit rollback. Only the fixture remains. No later read was recorded.';
        }

        draw(pending);
        notes.step.textContent = `Step ${step + 1}`;
        notes.heading.textContent = heading;
        notes.detail.textContent = detail;
        notes.diagnostic.hidden = step !== 3;
        notes.code.textContent = step === 3 ? uniqueError : '';
        notes.transition.hidden = !transition;
        notes.transition.textContent = transition;
        notes.guess.hidden = step > 3;
        notes.feedback.hidden = !feedback;
        notes.feedback.textContent = feedback;
        back.disabled = step === 0;
        next.disabled = step === last || !pick;
        if (announce) status.textContent = [message, transition, !pick && 'Choose a boundary to continue.'].filter(Boolean).join(' ');
      }

      function restart() {
        step = 0;
        started = false;
        prediction.value = '';
        status.textContent = '';
        render(true);
      }

      action.addEventListener('change', restart, { signal });
      prediction.addEventListener('change', () => {
        if (!started && prediction.value) {
          started = true;
          step = 1;
          render(true);
          return;
        }
        if (step === 3 && !prediction.value) step = 2;
        render(step === 3 || !prediction.value);
        if (step < 3 && prediction.value) status.textContent = 'Prediction set. Next is available.';
      }, { signal });
      find('nav').addEventListener('keydown', event => {
        if (event.key === 'Enter' && event.repeat) event.preventDefault();
      }, { signal });
      back.addEventListener('click', event => {
        if (event.detail > 1 || back.disabled) return;
        step--;
        render(true);
        if (back.disabled) prediction.focus();
      }, { signal });
      next.addEventListener('click', event => {
        if (event.detail > 1 || next.disabled) return;
        step++;
        render(true);
        if (next.disabled) (notes.guess.hidden ? back : prediction).focus();
      }, { signal });
      reset.addEventListener('click', () => {
        action.value = 'abort';
        restart();
      }, { signal });
      render();
    }

    disconnectedCallback() {
      this.#listeners?.abort();
      this.#listeners = undefined;
      this.shadowRoot.replaceChildren();
    }
  };
  Object.defineProperty(ConflictScope, 'sqliteLabRevision', { value: revision });
  customElements.define(tag, ConflictScope);
}
