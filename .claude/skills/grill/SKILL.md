---
name: grill
description: Use when a person is in the session and wants to settle the direction of a big, vague or risky idea themselves, asks to be grilled, or has an idea the factory refused with "needs a grill session". Interviews them in rounds until every decision is settled, records terms in GLOSSARY.md and lasting decisions as ADRs, marks the idea's direction as set, then hands off to plan. Never used unattended: there, plan refuses an idea this open.
---

# Grill

Reach a shared understanding before anything is built. Treat the plan as a
**decision tree**: each decision opens the ones that hang off it.

Read `PRODUCT.md` first. When it is empty, start with who the product serves,
the problem, goals, non-goals and ranked principles. Record the owner’s words
with their agreement before moving to feature decisions.

## Rounds

The **frontier** is every open decision whose prerequisites are already
settled. Ask the whole frontier in one round, numbered, each with your
recommended answer, worded so "yes" accepts it:

```
Q1 - <title>: <question, with the options if there are any>
-> Recommended: <your answer and the one-line reason>
```

Then wait. Each answer moves the frontier; recompute and ask the next round.
A question that depends on another open question waits for a later round.

## Facts vs decisions

- **Facts are your job.** Anything you can find in the code, docs or tools,
  look up yourself (a helper agent if you have one). Don't ask the user.
- **Decisions are the user's.** Put each one to them and wait.

## Write things down as you go

Use the `domain-docs` skill while grilling:
- When a term is settled, add it to `GLOSSARY.md` right away.
- When a decision is hard to reverse, surprising, and a real trade-off, offer an ADR.
- Point out when the user's words conflict with the glossary or the code.

## Done

The frontier is empty: every branch visited, nothing silently assumed. Then:

1. Post the decisions on the idea issue as one comment, each question with its
   answer, so the plan and later readers have them.
2. Mark the direction as set in the issue body. An issue filed with the Idea
   form has the line unticked; add it to one that was not:
   ```bash
   gh issue view <n> --json body --jq .body > body.md
   # "- [ ] Direction is set ..." becomes "- [x] Direction is set ..."
   gh issue edit <n> --body-file body.md
   ```
3. Run `plan` with them: they go into the spec under Direction as settled, not
   into the PR as decisions for you. If the person would rather have the factory
   plan it, swap the issue's `needs-human` label for `idea` instead and stop.

Don't build anything.

Adapted from Matt Pocock's `grilling` and `grill-with-docs` skills (MIT).
