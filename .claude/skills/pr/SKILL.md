---
name: pr
description: Use when writing or updating a pull request title and body. Produces a short, scannable PR a person can review in minutes: a sketch of the change, before/after evidence, the issue's criteria, the decisions only the owner can make, the assumptions made, and how risky the merge is.
---

# PR

The PR is the only place a person steers the factory. The reader is busy and is
deciding whether to approve. Skip preambles. Use the words in `GLOSSARY.md`.

## Title

Imperative and specific: "Add vote counting to the game engine". No prefixes
like "feat:" unless the repo uses them. A plan PR: "Plan: <name>".

## Body

```markdown
Closes #<n>        <a plan PR: "Refs #<n>">

## Summary
<the smallest sketch that makes the change clear: pseudocode, a call tree,
a component tree, or a shallow file tree. Two to ten lines.>

## Evidence
- **Before:** <failing test / output / screenshot>
  **After:** <passing test / output / screenshot>

## Acceptance criteria
- [x] <criterion you proved>
- [ ] <criterion not done, with why>
- [ ] <criterion only a person can check> (needs you)

## Decisions for you
### 1. <a question the owner can answer without reading code>
- [ ] <option> (recommended): <one-line reason>
- [ ] <option>: <what it changes or costs>

## Assumptions
- <a detail you settled without asking, and why. "None" if none.>

## Merge danger
**Door:** one-way | two-way   <one-way = hard to undo: data, schemas, public APIs>
**Blast radius:** <one word: local, module, app, data, users>
<one or two lines on what could break, only if not obvious>
```

A UI build PR includes the fresh reviewer’s `## Design review` table or `Not scored`.
For a directions PR, copy `Which direction?` and its options from `ui-design/directions.md`.

A plan PR replaces Evidence and Acceptance criteria with `## Tasks`: one line
per task file, with what blocks what. A PR with nothing for the owner to decide
leaves `## Decisions for you` out.

## Rules

- Tick a criterion only if the evidence shows it. "(needs you)" items stay
  unticked; they keep the PR from auto-merging, and the person checks them before merging.
- Decisions for you holds only what the owner decides; `plan` says what
  counts. Each is a `###` question with two or three options, exactly one
  marked `(recommended)`, and the work is built on the recommended ones. Leave
  every box unticked: the owner ticks one per question, and the PR cannot merge
  until they have. On a directions PR, each mockup already exists: the chosen
  option immediately becomes the reference. For other decisions, when they tick another option, `revise` redoes the work and
  marks that option `(applied)`.
- Assumptions is where you put every other question you would have asked. Lead
  with the ones most likely to be wrong. The reviewer corrects them with a
  `/revise` comment or by requesting changes.
- Pick the sketch that fits: logic as pseudocode, runtime flow as a call tree,
  UI as a component tree, a refactor as a file tree.
- When the project has a PR preview in AGENTS.md, link the host's deployment URL for the current commit under Evidence.
- UI changes: before/after screenshots at mobile and desktop (from `design-review`).
- No marketing words, no "This PR...", no restating the diff line by line.
- Run the title and body through `unslop` before posting.
- Under about 40 lines. Link to `.artifacts/` for detail.

Adapted from Matt Pocock's `pr` skill (MIT), itself based on Dex Horthy's
`show-me` skill (HumanLayer).
