---
name: ux
description: Use when a plan changes a screen, command, spoken interaction or device mode. Describe the person's journey, states, copy and recovery before splitting the work into tasks.
---

# UX

Read the issue, the owner's `PRODUCT.md` and the existing interaction. Walk through the
shortest real journey from the person's starting point to their goal. Include how
they recover when a prerequisite is missing or an operation fails halfway.

Use the `plan` spec template. Name each surface once and use that name throughout
the Experience section and its tasks. For each one, state its job, whether it exists
already and what leads visually, if anything. Give the default, loading, empty,
error, success and stressed states. When a state cannot occur, explain why.

### Review the journey

Answer these questions using the steps, copy or behaviour in the plan.

- Can a first-time user tell what they can do from the empty state?
- Does the primary action use a verb that predicts its result?
- Is the current selection, mode or pending operation visible where the person acts?
- Can a keyboard or assistive-technology user reach the same result and recover focus?
- Can someone return to their previous place with their work intact?
- Does a retry after a slow response preserve input and avoid duplicate effects?
- Does the error identify a next action the person can actually take?
- Can someone distinguish success from an operation that has only been queued?
- Does the journey still work with long names, many items, slow input or lost connectivity?
- Can the reviewer demonstrate each UI task's promised behaviour using the spec's own words?

Use [Interaction patterns](patterns.md) for common flows, [Voice and tone](voice.md)
for copy and [Non-web surfaces](surfaces.md) for platform-specific checks. Carry
unsettled product or taste choices into the plan PR as decisions for the owner.
