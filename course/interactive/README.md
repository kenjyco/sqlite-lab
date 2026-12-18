# Interactive course sources

Version 1 of [components.json](components.json) pairs each of the seven registered element names with its module file. Each placement links back to a component ID and records its own unique placement ID, Markdown comment marker, chapter, heading and matching static SVG fallback.

Manifest paths use forward slashes and are relative to the supplied repository root. Markdown image links are relative to the chapter document. Empty dependency lists mean the modules are self-contained. Each component has one placement in this course, and all fixed attribute maps are empty. The format allows more than one placement for a component, each with its own fixed attribute map.

The chapters, diagrams and text work without scripts. Each interaction
models a bounded example from its chapter. No interaction runs SQLite.
The only inputs are the controls shown for that example. There are no
supported attributes. Change a case to start that branch from its own
inputs. Reset or reconnect to return to the original state. Disconnecting
removes the instance’s listeners and displayed content.

In the LEFT JOIN and conflict traces, the first prediction takes you
from the inputs to step 2. Use Back to revisit the inputs. Revising
the prediction there leaves the trace in place until Next. A different
case or a reset starts the sequence over. Back and Next ignore repeated
Enter keydowns and extra clicks in a browser-recognized double-click.

Where a trace offers Reveal, choose a prediction for the current row,
case, group or call before revealing its outcome. The window comparison
needs both predictions. Revising a revealed choice updates the feedback
immediately. In the join loops, clearing the count hides the answer
without changing the number of distinct rows already revealed.

Each module registers one custom element. Repeating the same revision
leaves existing instances alone. A different or unmarked definition under
that name raises a conflict and leaves the registered definition in place.

For source maintenance, `sqliteLabRevision` on the constructor is an
immutable value of the form `sqlite.<slug>@<digest>`. The digest is the
lowercase SHA-256 of the UTF-8 module file with just those 64 digest
characters replaced by 64 ASCII zeroes. Recompute it when editing a module.
The mark distinguishes revisions by convention. It does not authenticate
third-party code or require a learner build.
