---
name: design-review
description: Use after building or changing UI, before shipping. Capture the surface and its reference, get an independent visual review and record scores and evidence in the PR.
---

# Design review

The builder gathers evidence. A reviewer who has never seen the build session
scores it. Use [rubric.md](rubric.md) for the ten items and pass thresholds.

## Builder

1. Start the app with its verification skill and walk the planned journey.
   When AGENTS.md names a preview host, verify its deployment is for the current PR
   commit and capture the journey there. If unavailable, capture locally and say so.
   Run `scripts/ui-check.sh` where installed. Resolve failing checks and read
   `.artifacts/ui/report.md` for unexpected motion or a measure near its limit.
2. Find the selected direction in the merged directions PR. For an existing
   surface use the project's named reference. Capture its frame at the same
   viewport width as the build, with the intended theme and state.
3. Capture the build at 375, 768 and 1280 pixels, in light and dark themes
   where supported. Include default, hover, keyboard focus, loading, empty,
   error, success and stressed content. For an existing screen also capture
   its state before the change. Store captures under `.artifacts/<task>/design/`.
4. Capture motion with `UI_VIDEO=1 scripts/ui-check.sh motion` or the
   project's recorder. Supply four frames across each changed transition.
   Include poster, first and mid-motion frames and the reduced-motion view
   for a scene or film. For desktop or hardware surfaces use native captures.
5. Compare the reference and build at the same width. With the UI kit, run
   `node scripts/compare-frames.mjs reference.png build.png round-1.png`.
   Without it, arrange the original frames side by side at matching scale.
   Include the originals so the reviewer can inspect details.
6. Give the reviewer **only** the captures and motion frames, chosen reference,
   STYLE.md and rubric. Keep implementation details and earlier scores out of
   each round. Supply image files in a format the reviewer can actually view.

## Independent reviewer

Use a fresh reviewer on `$DESIGN_REVIEW_MODEL` or the model named by
`factory.py step design-review`. When the harness cannot choose that model,
start a fresh context within the existing job and record its model. A separate
CLI requires an enforced shared worker budget and combined usage accounting.
If no fresh reviewer can read images, put `Not scored` under `## Design review`
and leave the PR for the owner.

Read the evidence and score the rubric. Cite the width, state or motion frame
that supports each score. Identify the smallest visible correction for a low
score. Report any missing evidence. Judge perceived motion from frames or clips;
only a device measurement can establish frame rate.

## Record and revise

Put all ten scores and their evidence under `## Design review` in the PR.
Keep the before/after images, measurements, findings and fixes in the evidence.
Fix visible problems and recapture before requesting a new independent review.
Stop after three rounds. A score below 3, a mean below 4, or unscored work
holds a UI PR for the owner. Mark any remaining device-only hand checks
“(needs you)”. Changes to a budget or baseline need their own explanation.
