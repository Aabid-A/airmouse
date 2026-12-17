---
name: new-project
description: Use when a person wants to start a new project, or to put an existing repo on the factory. Creates the GitHub repo if needed, installs the factory, sets up the server-side brakes, and files the setup tasks so the factory builds its own foundations.
---

# New Project

The one job a person starts by hand. After it, the factory runs on issues and
PR reviews.

## Before anything

1. `gh auth status` must pass. If not, stop and say so.
2. Confirm in one message: **repo** (`owner/name`), **visibility** (default
   private), **stack**, **one line on what it is**, and **who reviews**
   (a team or usernames). Creating a repo is visible to others, so wait for the yes.
3. Find the factory folder (the one containing `install.sh`).

## Steps

1. **Create and clone** (skip for an existing repo):
   `gh repo create <owner>/<name> --private --clone --description "<one line>"`.
2. **Install:** `<factory>/install.sh repo <project> --target <claude|agents|cursor|all>`,
   adding `--starter web` for a new React/TypeScript app or `--starter python`
   for a standard-library CLI. Add `--ui` to opt into the web design check kit.
   Starter source, tests and stack configuration belong to the project.
3. **Scaffold:** a short `README.md`, a `.gitignore` for the stack, the stack
   in `ARCHITECTURE.md`, and the reviewers in `.github/CODEOWNERS`. In
   `PRODUCT.md`, write only what the person told you, in their words; the rest
   is theirs to fill in, and you don't guess a goal or a principle. This is the
   only commit ever made on `main`: `ALLOW_MAIN=1 git commit ...` and
   `ALLOW_MAIN=1 SKIP_CHECKS=1 git push`. An existing repo gets a branch and a PR instead.
4. **Server-side brakes**, once the scaffold is on `main`:
   `<factory>/github/setup.sh <owner>/<name>`. If the ruleset fails (private
   repos on a free plan can't have one), tell the person: without it no checks
   hold a merge, so agents leave auto-merge off and they merge by hand.
5. **File the setup tasks** with the Task form's headings (see the `plan`
   skill), labelled `ready`, each blocked by the one before where it matters:
   - For a generic install, fill in `scripts/check.sh` (format, lint, types,
     affected tests for `--quick`, full suite for CI), remove its guard and
     configure the runtime in `.github/workflows/checks.yml`. For a starter,
     run its existing full check.
   - Write "Where things go" in `ARCHITECTURE.md`; record the stack as the first ADR.
   - Start `GLOSSARY.md` with the core domain terms (`domain-docs`).
   - First project rules in `CODING_STANDARDS.md`.
   - Once the app runs: `create-verification-skill`.
   - For a UI, run `taste` with the owner to settle STYLE.md and the reference
     notes. Record their mode and references in `AGENTS.md` Conventions.
     File a task to build design tokens and base styles
     from the kit's token file, and wire `scripts/ui-check.sh` (`ui.config.json`).
   Then file the product itself as an Idea issue. A whole product is too open
   for the planner to take unattended: offer a `grill` session on it now, which
   ends with its direction marked as set.
6. **Turn the factory on.** These need a person, because they hold credentials.
   Print them for the person to run (see "Turn it on" in the factory README):
   the `FACTORY_GH_TOKEN` and model secrets, then
   `gh variable set FACTORY_AGENTS --body on --repo <owner>/<name>`.
7. **Report:** the repo URL, the issues filed, and what the person still has
   to do. Name `PRODUCT.md` first: until it says who the product is for, its
   goals and its non-goals, the planner asks about every direction choice.

## Rules

- Private by default. Never commit secrets, and never ask for one in chat.
- Don't build features here. Setup only; the work goes through issues.
