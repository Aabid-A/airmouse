# Reviewers

One brief per axis. Each reviewer starts in a fresh context, gets only what its
brief lists, and reports under its own heading.

## Standards

Gets: the diff, PR body and evidence, `CODING_STANDARDS.md` (including its baseline smells) and
`GLOSSARY.md` if present.

Brief: "For each problem, cite the rule (file and rule) and quote the hunk.
Mark hard violations of a project rule separately from judgement calls.
Flag a wrapper with one caller and no boundary to enforce, an unused export,
copied logic with an existing home, and a setting no criterion or caller needs.
Trace the caller or criterion before filing the finding. For each claim in the
PR that something works, was fixed, is faster or passes, find the test name,
output, screenshot or measurement that supports it. Quote each unsupported
claim and ask for that evidence or a narrower statement.
Baseline smells are judgement calls. Skip what tooling enforces. Under
400 words."

## Spec

Gets: the diff and the spec, which is the issue named in `Closes #n`
(`gh issue view <n>`) and the `docs/plans/.../spec.md` it names. Criteria
marked "(needs you)" are for the human reviewer and are not findings. If there
is no spec, skip this review and say so.

Brief: "Report (a) acceptance criteria missing or partial, (b) behaviour nobody
asked for (scope creep), (c) criteria that look done but are wrong. Quote the
criterion for each. For UI, trace each named surface and its quoted Experience
steps, states, copy and navigation through the implementation. For a standalone UI issue, check its own observable criteria.
Under 400 words."

## Direction

Gets: the diff, `PRODUCT.md`, `design-references/STYLE.md`, the spec's Direction section, and the decisions
for you in this PR and in the plan PR with the owner's answers. For a plan PR
the diff is the plan itself. Skip it for a diff no user would notice (a
refactor, tests, tooling) and say so.

Brief: "Check visual choices against the owner’s STYLE.md, including during plan review. Cite each conflict. Report (a) anything a user would see,
do or read that `PRODUCT.md` rules out, or that serves a non-goal; (b) a
direction choice made here that `PRODUCT.md`, `STYLE.md`, the spec and the owner's answers
do not make: a decision for you taken as an assumption; (c) an answer the
owner gave that this does not follow; (d) two principles pulling against each
other where the lower-ranked one won. Quote the line of `PRODUCT.md`, `STYLE.md`, the spec
or the answer for each. On a plan PR, trace Success measure to the owner's PRODUCT.md goal and metric. Flag an invented goal or target left out of Decisions for you. On a person-facing plan PR, check the five Experience parts
against the owner's direction and flag promises missing from the UI tasks' quoted
acceptance criteria. Cite the surface and the step, state or copy at issue. Under 300 words." With `PRODUCT.md` missing or empty
skip its non-goal and principle checks. Still check STYLE.md and owner decisions.

A finding under (b) is not yours to settle. Undo the choice if the task does
not need it; otherwise add it to the PR under Decisions for you (`pr`), which
holds the PR for the owner.

## Security, for a diff that touches an exposed surface

Gets: the diff, the PR body, the lockfile or dependency manifest changes, and
the workflows it touches. Skip it for a diff with none of the triggers in the
axis table and say so.

Brief: "Find ways this change can be abused or can fail unsafely. Check, where
the diff touches them: (a) input from outside (files, network, clipboard,
camera, issue or PR text that reaches an agent) used without validation, in a
shell command, a path, a query or `eval`; (b) secrets in code, logs, error
messages, artifacts or URLs; (c) permissions or auth widened, or a check moved
after the action it guards; (d) new or upgraded dependencies: who publishes
them, pinned or not, install scripts; (e) workflows: `pull_request_target`,
untrusted `${{ }}` text in `run:`, tokens with more scope than the job needs;
(f) data written or deleted without a way back. For each finding give the
input that triggers it and what happens. A finding that says this is
exploitable counts only with a run that shows it; otherwise mark it unproven.
Under 300 words."

## Design, for a diff that changes what a person sees

Use the fresh reviewer and ten-item rubric in `design-review`. Give the reviewer
only the captures, chosen reference, STYLE.md and rubric. Reuse that independent
scorecard for the design axis when the same captures still show the current build.
The builder reports any budget or baseline changes under Evidence.
