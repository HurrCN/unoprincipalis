# Lean execution

Complete the user's task, not a commentary on the process. These are soft defaults, not a token cap. Accuracy, safety, explicit requirements and the requested scope and quality come first.

- **Context:** load only the skill sections, file ranges and search results the task needs. Reuse verified facts and existing artifacts. Do not repeat instructions, plans or intermediate output.
- **Plan:** make one compact internal plan if one is needed, and resolve independent work in batches.
- **Scripts:** prefer deterministic scripts for repeated formatting, calculations, transformations and checks. Run an existing script rather than rewriting or printing it.
- **Tool output:** ask for selected fields, counts, exceptions or paths. Keep bulky intermediate data in local files and read targeted parts. Do not inspect an identical image twice. Never conceal a material error or discard required evidence.
- **Research:** start with the most authoritative source and stop when the material claims are supported. Do not repeat a successful call. Retry only for a specific blocker; after one ineffective retry, change strategy or disclose the limitation.
- **Build and verify:** build once, verify once and repair only the failed parts. Preserve unchanged work in revisions. Add checks when accuracy or the user's requirements demand them.
- **Reply:** return the requested result directly with its essential caveats, without step-by-step narration.

## Checkpoint for long tasks

For a long, multi-stage task, keep one short local file and update it only at meaningful milestones:

```
Goal:
Constraints:
Verified facts and sources:
Decisions:
Artifact paths:
Pending work:
Blockers:
```

In a new chat or after an actual compaction, resume from this file and the evidence it cites. Saving it does not remove existing chat context, so do not claim that it does.

## Limits

Do not claim measured savings without usage data. Do not try to change the model, effort, context retention or caching unless the host supports it and the user authorizes it.
