---
name: plan
description: Use when an idea, a feature request or an issue labelled idea needs to become buildable work. Checks the idea against PRODUCT.md, settles the details without asking, puts what only the owner decides to them as decisions, writes a spec and small task files under docs/plans/, and opens a plan PR. Merging that PR is the owner's yes; the factory then creates the task issues.
---

# Plan

Goal: one plan PR the owner can answer and approve in minutes. Nothing is built
and no task issue exists until it merges. One small task needs no plan: file it
with the Task issue form instead.

## Steps

1. **Read the idea:** `gh issue view <n> --comments`. If a person asked in the
   session and there is no issue, create one from their words (no label) and use
   its number.
2. **Find the facts yourself.** Read `PRODUCT.md`, the code, `GLOSSARY.md`,
   `docs/adr/` and `ARCHITECTURE.md`. Never ask for something you can look up.
3. **Sort every open decision** into the two kinds below, as a tree: each
   decision opens the ones that depend on it.
4. **Decide whether to plan it.** A person in the session who wants to settle
   the direction themselves gets `grill`. Unattended, plan the idea if its
   "direction is set" box is ticked, or if it is small (below). Refuse anything
   else, then stop:
   `python3 <skills-dir>/dispatch/factory.py refuse <n> --why "<the questions a grill session has to settle>"`
5. **Write the spec** to `docs/plans/<n>-<slug>/spec.md`, built on your
   recommended answer to every decision for you. Use [the spec template](spec-template.md).
   Declare the surface kinds. For a person-facing change, use `ux` to write the
   journeys, surface inventory, states, copy and navigation before splitting tasks.
6. **Split it into tasks**, one file each: `01-<slug>.md`, `02-<slug>.md`, in the
   order they can be built. Each is a vertical slice that works end to end and
   fits one PR. Use [the task template](task-template.md). For UI tasks, name the
   surfaces from the inventory and quote the relevant Experience lines in the criteria.
   Mark a new screen, lead or mode as `new`, `new lead` or `new mode` in the inventory.
   A new nonvisual interaction needs only Experience. For a visual change,
   give it a UI directions task (`Direction gate` 2, or 3 for a landing or hero) and
   a UI build task for the same surface, directly blocked by the directions task.
   Scope directions to reference files, and include cleanup of losing options in
   the build task's Files. Changes within an existing direction go straight to build.
   Under `## Success measure`, name the PRODUCT.md goal and metric, the
   expected change and the source of the measurement. Include instrumentation
   work in task criteria when the project has analytics, including any missing
   events needed for this measure. If
   the owner has yet to set a measurable goal, propose one as a plan decision.
7. **Check the draft** with `python3 <skills-dir>/dispatch/factory.py validate --plan-dir docs/plans/<issue>-<slug>`.
8. **Open the plan PR:** `start` on branch `agent/<n>-plan`, commit only the plan
   (plus glossary terms and ADRs), then `ship`. The body says `Refs #<n>`, lists
   the tasks one per line with what blocks what, then the decisions for you,
   then the assumptions most likely to be wrong (`pr` has the layout).

The owner ticks one option per decision and merges. If they tick an option you
did not recommend, or comment `/revise`, `revise` redoes the plan to match.
After the merge, `factory.py dispatch` creates one issue per task file, links
them as sub-issues of #<n> and labels them `ready` or `blocked`.

## Two kinds of decision

A **decision for you** belongs to the owner. It is one of:

- product direction: who it is for, what it does and leaves out, what a person
  sees, does and reads. The test: two sensible owners could choose differently,
  and a user would notice which one they chose;
- taste: the look, the motion, the voice;
- a one-way door: data, schemas, auth, money, a public API;
- more spend, making something public, or deleting the owner's data.

It is open only where `PRODUCT.md`, the issue, an ADR and
`design-references/STYLE.md` all leave it open. Where one of them answers it,
cite the line and move on. With `PRODUCT.md` missing or empty, every direction
choice is open. An idea that needs what `PRODUCT.md` rules out (a non-goal, or
a principle ranked below another) makes that the first decision: quote the
line and recommend what `PRODUCT.md` says.

Give each one two or three options, your recommendation and a one-line reason.
Never answer one yourself: no ticked box, and no part left unplanned because
it is open.

Everything else is an **assumption**: a detail an engineer would notice and a
user would not. Take the option you would recommend and write it in the spec
with a one-line reason. A decision of either kind that is hard to reverse also
gets an ADR (`domain-docs`) in this PR.

## Small

An idea is small when all three hold. Count them; this is not a judgement call.

1. It fits in three task files or fewer.
2. It changes screens, commands or endpoints that exist, and adds none.
3. It leaves two decisions for you or fewer.

## Rules

- Small beats complete. A task that needs two PRs is two tasks.
- No vague criteria ("works well"). Each one is checkable.
- Fill in Files. Tasks whose files overlap run one at a time, and a task with
  none runs alone. Name files or focused subdirectories. A whole top-level directory fails validation.
- Difficulty picks the worker's model, so judge it, don't default it.
  **hard**: hard to undo (data, schemas, auth, money, public APIs), concurrency
  or caching, a UI lead or scene, several modules, or no existing pattern.
  **easy**: mechanical, with an example in the repo (copy, config, a rename).
  **normal**: the rest. A task that is hard because it is big should be split.
- Block a task only on what it really needs; every blocker is a wait.
- Never create task issues by hand. The merged plan is the only source.
- When you refuse, name the questions: "who may vote, and what ends a round",
  not "needs more detail". The owner reads them as the agenda for the session.

Spec format adapted from Matt Pocock's `to-spec` skill (MIT).
