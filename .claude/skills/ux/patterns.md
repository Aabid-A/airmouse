# Interaction patterns

| Pattern | Design the normal path | Rehearse the edge case |
|---|---|---|
| Form | Put labels beside fields, show the expected format and name the result on the submit button. | Submit invalid input, correct the first error with the keyboard and retry. Valid fields retain their values. |
| Table | Show the columns that support the decision. Preserve filters, sort and position when opening a row and returning. | Distinguish an empty collection from a filter with zero matches. Explain how to add a first item or clear the filter. |
| Dashboard | Name the question each measure answers, its units, its source and when it was updated. | Show the age of stale data. Keep unavailable measures distinct from measured zeroes. |
| Settings | Group controls by the job they affect. Say when a change takes effect and where it applies. | Leave with an unsaved edit, then try a save that fails. Make pending changes visible and recoverable. |
| Onboarding | Take the person to one useful result. Ask for a permission when a step needs it. | Decline the permission. Explain what still works and how to grant it later. |
| First run | Give an empty workspace an action that produces the first real item. | Return after setup without data. Show what to do next without repeating completed steps. |
| Destructive action | Name the affected item, scope and consequence at the point of confirmation. Prefer undo when recovery is possible. | Cancel using the keyboard. For a partial failure, identify what changed and make retry safe. |
