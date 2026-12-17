---
name: code-structure
description: Use while building a feature, when deciding where logic belongs, when two flows duplicate the same operation, before adding a new helper, or when building a loop over a camera, sensor or other device. Points at the project's own architecture rules in ARCHITECTURE.md and gives the defaults that apply where it is silent.
---

# Code Structure

Read `ARCHITECTURE.md` at the repo root first: it says where things go in this
project. It and the code already there win over the defaults below.

## Defaults

1. **Search before writing.** Grep for an existing function that does the job,
   then extend or reuse it. Agents duplicate code by default; don't.
2. **Entry points orchestrate.** Handlers, actions, routes and jobs decide *what*
   and *when*: validate input, call services, shape the response. No business
   logic inline.
3. **Services own the how.** One module per domain operation, with explicit
   inputs and a structured return value. No hidden globals, no reaching into
   request objects.
4. **Extract on the second use.** When two flows share mechanics, move the
   shared part into a service. Not on the first use.
5. **Small diffs.** Don't refactor unrelated code in a feature PR.

## Desktop apps, devices and real-time loops

The defaults above are about requests. An app that runs a loop over a camera,
microphone, sensor or timer needs these as well:

1. **Pipeline stages.** Split the loop into capture -> process -> decide ->
   act. Each stage is a plain function or object with explicit inputs and
   outputs: frames in, landmarks out; landmarks in, a gesture out; a gesture
   in, a cursor command out.
2. **Devices behind one interface each.** The camera, the OS cursor, the
   screen and the clock are passed in, never imported inside the logic. Tests
   and the verification skill swap them for a recorded clip, a fake cursor
   that records moves, and a fixed clock.
3. **Time is an input.** Logic that smooths, debounces or times out takes
   timestamps from the frame, not from `time.time()`. Replaying the same clip
   then gives the same output.
4. **State machines are explicit.** Modes such as idle, tracking, dragging and
   paused are named states with named transitions, in one place, tested
   transition by transition.
5. **Keep the loop thread lean.** Slow work (model loading, file writes,
   network) never blocks the capture loop. Bounded queues between threads drop
   the oldest item, never the newest, and their size is a setting.
6. **Measure, don't guess.** Each stage can report its time per frame, so a
   speed budget in `TESTING.md` can be checked.

## Before finishing

- No duplicated logic you could have reused.
- Names say what the function does, in the words of `GLOSSARY.md`.
- Each new service has a test through its public interface.
- New kind of thing with no home in `ARCHITECTURE.md`? Add the line there in
  the same PR, so the next agent finds it.
