# Directions task

Use the issue's `Direction gate` field for a new screen, lead or mode. Work
on `agent/<issue>-directions`. The separate build issue stays blocked while
the owner compares the options.

1. Read the named surfaces, journeys and copy in the plan. Read the owner's
   `design-references/STYLE.md`, then pick named references from `INDEX.md`.
   Read their Like and Skip notes. Keep the same user task and content across
   the options so the owner can see what the direction changes.
2. Make two light mockups, or three for a landing or hero, as the issue
   specifies. Vary composition, typography or the lead in ways the owner can
   distinguish. Use disposable code or the owner's tools. Keep production
   implementation for the blocked build issue.
3. Commit each option's reference files under
   `design-references/directions/<issue>/<option>/`. Include 375- and 1280px
   stills. Add a short clip or labeled motion frames where timing matters.
   Use compressed assets, at most 1 MiB per still and 4 MiB per option.
4. Open a PR closing the directions issue. Show both widths for each option
   with branch-pinned image links and name its source reference. Include
   exactly one decision in this shape. Each option names its committed path.

       ## Decisions for you
       ### Which direction?
       - [ ] A. Tally wall, `design-references/directions/41/a/` (recommended)
       - [ ] B. Running total, `design-references/directions/41/b/`

5. Explain the recommendation in one line. Use `ship` to hand the issue
   over in `needs-review`, with every option unticked, and stop. The owner
   ticks one option and merges. Either choice is ready to use.

The build worker gets the checked line and the merged PR number in its brief.
Use the chosen files as the screen's reference, record that path in the PR,
and delete the losing options from the working tree in the build change.
