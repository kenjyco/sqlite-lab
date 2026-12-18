# Native extensibility crosses into host code

Identify who registers each callback and who invokes it.

SQL can cross into host code through functions, collations and virtual tables.
This contract study traces dispatch, trust and resource ownership across those
interfaces, extension loading and changesets.

**Documentary · SQLite extension interfaces.** Predict where the same
`twice` query fails with and without registration. Then use the mechanism and
ownership tables to locate the next callback and who releases its state.
Prerequisites:
[VDBE programs and engine layers](../034/README.md) and
[Prepared statement and native API lifetime](../038/README.md).
Use the guide’s [Documentation contracts](../../OPERATORS-GUIDE.md#documentation-contracts).
Read the official references and note their access dates and version applicability
as you work through the dispatch and ownership tables on paper.

The SQL below is hypothetical input for reasoning about native dispatch.
No callback implementation is supplied. No SQL, API call, registration, build,
code download for execution, database open or extension loading is performed.
All runtime cases are **NOT RUN**; capability availability is **UNKNOWN**.

## Initial predictions — separate from the cited contracts

- Given a successfully registered, pure one-argument scalar `twice`, baseline
  `SELECT twice(3);` predicts one SQL INTEGER value **6**. Changing only the
  argument, `SELECT twice(4);`, predicts INTEGER **8**.
- Design policy: accept only SQL INTEGER inputs whose doubled value fits a
  signed 64-bit SQL INTEGER; reject other storage classes and out-of-range
  inputs using `sqlite3_result_error`. In particular, `SELECT twice('bad');`
  predicts a callback-defined execution error, not automatic text coercion.
- Without registration, both `SELECT twice(3);` and
  `SELECT twice('bad');` predict missing-function **preparation failure**.
  No `twice` callback runs, so neither case reaches its input-error policy.
- A deterministic label does not make host code pure or sandboxed. A SELECT
  can invoke native callbacks or a virtual table with external I/O or effects.
- Reversing a collation's ordering contract changes dependent index
  assumptions; planning a virtual-table scan does not prove safe row access.
- Dynamic loading requires a separate trusted native-code decision. A
  changeset captures eligible changes, not an entire database or a replication
  service. Every hypothetical resource needs an explicit lifetime owner.

## Sources and target applicability

Target: **SQLite 3.43.2**. Live official pages may describe later releases;
this lesson uses the named longstanding contracts, not later API additions.
The version-matched
[`version-3.43.2/src/sqlite.h.in`](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in)
is optional reference material for declarations, flags and comments: it is
header **input**, not a generated installed header or proof of runtime support.
Session declarations are documented separately in the session references.

Source keys for the tables:

- **F:** [Application functions](https://www.sqlite.org/appfunc.html),
  [sqlite3_create_function_v2](https://www.sqlite.org/c3ref/create_function.html),
  [result APIs](https://www.sqlite.org/c3ref/result_blob.html),
  [value type](https://www.sqlite.org/c3ref/value_blob.html).
- **C:** [sqlite3_create_collation_v2](https://www.sqlite.org/c3ref/create_collation.html).
- **V:** [Virtual-table mechanism and methods](https://www.sqlite.org/vtab.html),
  [sqlite3_create_module / v2](https://www.sqlite.org/c3ref/create_module.html).
- **L:** [Run-time loadable extensions](https://www.sqlite.org/loadext.html),
  [sqlite3_load_extension](https://www.sqlite.org/c3ref/load_extension.html),
  [sqlite3_enable_load_extension](https://www.sqlite.org/c3ref/enable_load_extension.html),
  [database configuration](https://www.sqlite.org/c3ref/c_dbconfig_defensive.html#sqlitedbconfigenableloadextension).
- **S:** [Session introduction](https://www.sqlite.org/sessionintro.html),
  [session API reference](https://www.sqlite.org/session/intro.html),
  [sqlite3session_delete](https://www.sqlite.org/session/sqlite3session_delete.html),
  [sqlite3session_changeset](https://www.sqlite.org/session/sqlite3session_changeset.html),
  [changeset iterator finalization](https://www.sqlite.org/session/sqlite3changeset_finalize.html).
- **Lifetime:** [Statement finalization](https://www.sqlite.org/c3ref/finalize.html),
  [connection closure](https://www.sqlite.org/c3ref/close.html),
  [sqlite3_free](https://www.sqlite.org/c3ref/free.html).

Official references were accessed and independently reviewed on **2026-11-17**.
The named interfaces and trust flags are applicable to the 3.43.2 target; live
pages may include newer features outside this lesson. This source review does
not establish installed headers, enabled modules or an actual native trace.

## Scalar dispatch and error contract — not executed

Assume successful registration of exactly one argument on the connection that
prepares the SQL, and ordinary successful preparation/execution except where
specified. The intended callback is pure by **design assumption**, not because
SQLite enforces purity. No assertion about call count or optimizer placement
follows from these examples. Sources: **F**, plus the
[prepare contract](https://www.sqlite.org/c3ref/prepare.html) and
[step contract](https://www.sqlite.org/c3ref/step.html).

| Hypothetical SQL / state | Dispatch responsibility | Predicted value or error boundary |
|---|---|---|
| Registered: `SELECT twice(3);` | Resolve the registered scalar; callback checks the SQL storage class and safe doubling range, then supplies an integer result | Baseline: one row, INTEGER **6** |
| Registered: `SELECT twice(4);` | Same registration and policy; only input changes | Controlled variation: one row, INTEGER **8** |
| Registered: `SELECT twice('bad');` | Callback rejects TEXT using `sqlite3_result_error` | Execution/step error, ordinarily `SQLITE_ERROR`; no successful result row. Exact message is not prescribed |
| Unregistered: `SELECT twice(3);` | Name resolution cannot find `twice` | Prepare fails: missing function, `SQLITE_ERROR`; no callback or result row |
| Unregistered: `SELECT twice('bad');` | Same unresolved function, before callback policy could apply | Prepare fails: missing function, **not** callback rejection |

The explicit accepted range is **−4611686018427387904 through
4611686018427387903**, inclusive: doubling must fit signed 64-bit INTEGER.
“Representable doubling range” does not mean conversion to floating-point
DOUBLE. SQL NULL, REAL, TEXT and BLOB are rejected under this chosen policy,
even if a textual value looks numeric. This is an application contract, not
SQLite's automatic conversion rule. Checking the original value type and
range is conceptually necessary; merely requesting an integer conversion
would not establish that policy. There is no callback code here. (**F**.)

## Five mechanisms — dispatch, variation, errors and capability

All entries are documentary contracts. The presence of API documentation is
not evidence that this host supplies a feature, module, registration or library.

| Mechanism / sources | Dispatch responsibility | Controlled distinction | Error boundary | Capability uncertainty |
|---|---|---|---|---|
| Scalar function, `sqlite3_create_function_v2` (**F**) | Register connection-local name, arity and callbacks; scalar callback computes a SQL value | `3` → `4` changes predicted result `6` → `8`; flags describe separate properties, below | Registration return must be checked; unresolved name fails prepare; registered callback can report an execution error | Core callback API, conceptually independent of dynamic loading; actual registration and runtime not tested |
| Collation, `sqlite3_create_collation_v2` (**C**) | Comparison callback returns negative, zero or positive for less than, equal or greater than under a consistent ordering | Reverse intended ordering while preserving consistency; all dependent index-order assumptions must be reconsidered | Check registration result. Comparator return values are ordering, **not** an ordinary error-code channel; inconsistent results make behavior undefined | Core callback API; no named collation registered or indexed data tested |
| Virtual table, `sqlite3_create_module` (**V**) | Module provides table/cursor methods. `xBestIndex` evaluates usable constraints and advertises a plan/cost; `xFilter` starts a scan, `xNext` advances, `xColumn` supplies column values (`xEof` tests exhaustion) | Change available constraints/estimated cost versus change actual rows: planning and row provision are different responsibilities | Registration, connection/planning and execution methods have distinct error paths. Planning success does not establish safe execution or source consistency | Core module-registration interface is distinct from any particular optional module/build; actual module availability unknown |
| Loadable extension (**L**) | Host explicitly permits loading a trusted native library; a compatible initialization entrypoint runs and may register functions, collations or modules | A SQL name could instead have been statically registered; its presence proves neither dynamic loading nor permission to load | Permission, library resolution, compatibility and entrypoint initialization can fail; loading native code is itself a trust boundary | Dynamic loading may be omitted, including with `SQLITE_OMIT_LOAD_EXTENSION`; no enablement or loader test here |
| Session / changesets (**S**) | Session object records eligible attached-table changes; changeset application handles conflicts through a caller callback | Capture selected eligible changes versus whole-database backup or automatic replication: these are not equivalent | Check session creation/attachment, changeset generation and apply returns; conflicts and callback decisions matter, not automatic convergence | Specific build support required, commonly both `SQLITE_ENABLE_SESSION` and `SQLITE_ENABLE_PREUPDATE_HOOK`; version alone is insufficient; unavailable support parks execution |

**Collation consistency:** sign reversal on swapped arguments, equality
consistency and transitivity are required by **C**. Reversing a valid intended
order is a conceptual variation, not permission to replace an indexed
collation in a real database. No index is created, mutated or rebuilt here.

**Virtual-table boundary:** constraints and cost estimates are planning inputs,
not a sandbox. Host code can perform external I/O or side effects during
planning as well as row access. SQL syntax alone does not constrain module
behavior. The module must honor the constraints it claims to consume. (**V**.)

**Session eligibility.** By default, capture considers attached ordinary
tables with a declared PRIMARY KEY, and skips rows with NULL in any key
column. SQLite 3.43.2 documents an optional `SQLITE_SESSION_OBJCONFIG_ROWID`
setting for tables without a declared key, set before the first table
attachment. [3.43.2 session header](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/ext/session/sqlite3session.h)

Capture must be attached and configured as documented. A changeset
is a selected logical change stream, not schema, all unchanged data, a complete
database image, or a transport/conflict policy for automatic replication. (**S**.)

## Flags and rejected SELECT-only loading proposal

Under **F**, `SQLITE_DETERMINISTIC` asserts repeatability for the same inputs;
it does **not** certify purity, prohibit filesystem effects, or sandbox the
callback. `SQLITE_DIRECTONLY` restricts invocation from schema-controlled
contexts (such as views, triggers and schema expressions), rather than
confining native host code. `SQLITE_INNOCUOUS` asserts a trusted safety property
and should be set only after auditing the function; it is not a safety check
performed by SQLite. Neither flag confines host code. These properties are
separate from arity and the input-validation policy above.

**Rejected exact proposal:** “enable SQL load_extension for all input because
only SELECT is permitted.” A SELECT may invoke a native scalar callback,
collation or virtual table, including external I/O or other side effects;
SQL `load_extension` can load and initialize native code. Syntactic read-only
SQL is **not a permission boundary** for host behavior. Allowing all input to
select a library/entrypoint crosses the native-code trust boundary, not merely
a database-write boundary. Reject the proposal without executing it. (**F**,
**V**, **L**.)

Loading is disabled by default. The documented safer distinction, if a separate
host design ever needs trusted loading, is API-only permission through
`sqlite3_db_config` with `SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION`: this can enable
the C loader without enabling the SQL `load_extension` function. By contrast,
`sqlite3_enable_load_extension` enables both C and SQL loading. API-only loading
still executes trusted native code; it is not sandboxing. **No enabling call,
SQL loader invocation or library load is authorized or performed here.** (**L**.)

## Hypothetical live ownership and release obligations

This is an ownership checklist, **not a cleanup transcript**. Actual live
resources created by this lesson: **NONE**. Retain callback state and executable
callback code until all possible calls are finished; do not free a context
merely because one SQL statement ended. Finalize owned SQL statements first;
release other dependents before checked connection closure. See **Lifetime**.

| Mechanism / sources | Hypothetical live ownership | Required release and failure distinction |
|---|---|---|
| Scalar registration (**F**) | Connection registration retains application context; callback arguments/context are not newly owned allocations for the application to free | `sqlite3_create_function_v2` invokes supplied `xDestroy` when the registration is replaced/deleted or the connection closes, and **also when registration fails**. Do not dispose the same context again after that destructor |
| Collation registration (**C**) | Successful registration retains comparison context and valid callback code | `sqlite3_create_collation_v2` invokes `xDestroy` when a successful registration is deleted/replaced or the connection closes. **It does not invoke `xDestroy` on registration failure**: caller must dispose that context on failure. Do not copy the function-v2 failure rule or double-free |
| Module registration (**V**) | Module structure/callbacks must remain valid while used; a static module definition is a typical lifetime choice. Client data belongs to its specified owner | Plain `sqlite3_create_module` has **no automatic client-data destructor**. Caller must retain and eventually release owned client data safely. The v2 variant's destructor runs when client data is no longer needed and on failed registration; do not release twice |
| Virtual-table instances and cursors (**V**) | Table instance and each opened cursor have separate resources, possibly external handles | Finish/finalize SQL statements so cursor work is done; `xClose` releases cursor resources. `xDisconnect` releases a connection's table instance without destroying the underlying table; `xDestroy` handles table destruction and its instance resources. Implement these distinct contracts, not interchangeable frees |
| Dynamic load (**L**, **Lifetime**) | Connection, extension registrations/callback state and any allocated loader error message have separate lifetimes | If `sqlite3_load_extension` allocates an error buffer, release it with `sqlite3_free`. Finalize statements and release dependents before closing the connection; ordinary library unloading is SQLite-managed. Do not invent a manual `dlclose` step |
| Session / changesets (**S**, **Lifetime**) | Session object, generated changeset allocation, optional iterator, and apply/filter/conflict callback state are distinct | Delete session using `sqlite3session_delete` **before closing its database connection**. Finalize each caller-created changeset iterator while its input buffer is still valid, then free the generated buffer with `sqlite3_free`. SQLite owns the iterator borrowed by an apply conflict callback. Keep callback state valid until its calls complete; check API returns and do not double-free |

The hypothetical loader row describes ordinary loading only; it makes no claim
that every extension must unload at connection close. No special persistent
loading mode or manual native-library lifetime procedure is used here.

## Actual review / execution status and stop

| Evidence | Actual status |
|---|---|
| Initial predictions | Preserved above; not observed results |
| Source access, access date and 3.43.2 applicability check | Official references accessed 2026-11-17; named longstanding contracts reviewed for target 3.43.2 |
| Dispatch/error/ownership table and rejected proposal | Historical documentary review on 2026-11-17 checked the source, errors and ownership |
| Baseline, variation and both registered/unregistered negative branches | **NOT RUN** |
| Native version, feature gates, module availability and loading permission | **UNKNOWN / NOT TESTED** |
| Registration, callbacks, extension loading and session capture/apply | **NOT RUN** |
| Runtime release / artifact evidence | **NOT RUN**; no runtime resources created, no runtime cleanup required |

The historical documentary review covered the cases above. All runtime entries remain NOT RUN. It checked the predicted INTEGER values, chosen error
policy versus name-resolution failure, all five dispatch boundaries, flag
limitations, capability uncertainty and asymmetric destructor rules.
No module was tested or enabled, and no callback was sandboxed. Optional
executable traces require a separate bounded procedure.

Next: [VFS and the limits of durability evidence](../040/README.md).

Course chapter · [Prepared statements, extensions and VFS](../../course/14-prepared-statements-extensions-and-vfs.md)
