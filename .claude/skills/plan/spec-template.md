# Spec template

Put the `Surface:` line below the title. List affected kinds separated by commas.
For a change with no person-facing surface use `Surface: none` and omit Experience.
Otherwise fill in all five parts with the `ux` skill. Give each surface a unique
name without a comma, and keep the inventory table's columns in the order shown.
For a new screenless command, spoken exchange or haptic signal, use `new nonvisual`
with lead `none`. A new TUI, display or other visual surface uses `new`.
A spoken exchange marked `new` with lead `none` also skips visual directions.

```markdown
# <name>

Surface: <web, desktop, native, cli, voice, hardware, or none>

## Problem
<the user's problem, from their point of view>

## Solution
<what changes for the user>

## User stories
1. As a <who>, I want <what>, so that <why>

## Experience

### Journeys
1. <where the person starts and what they do>
2. <what happens next and how they know they are done>

### Surfaces
| Name | Kind | Job | Lead | New or existing |
|---|---|---|---|---|
| <name used in task files> | <one declared kind> | <what the person does here> | <scene, film, motion sequence or none> | <new, new lead, new mode, new nonvisual or existing> |

### States
<For each named surface, describe default, loading, empty, error, success and stressed
(long content, many items, a slow connection). Explain any state that cannot occur.>

### Copy
<Actual headings, action verbs and error messages, using PRODUCT.md's Voice.>

### Navigation
<How the person reaches each surface, goes back, cancels or undoes the action.>

## Direction
- <each decision for you>: <the answer this plan is built on>
<The owner's ticks in the plan PR make these final. "None open" if PRODUCT.md and the issue settled it all.>

## Decisions
<modules to build or change, interfaces, data and API changes. No file paths.>

## Assumptions
- <a detail settled without asking>: <one-line reason>

## Success measure
Goal: <the applicable PRODUCT.md goal>
Metric: <the goal's metric, target or direction of change, and where to read it>

## Testing
<the highest public seams to test through, and what each test proves>

## Out of scope
```
