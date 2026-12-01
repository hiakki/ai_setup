# A handoff that another worker can use

Use the application's existing issue, design record or task document. For a small
task, the conversation is enough. No remote publication, HTML companion or new
service is required by this skill. Preserve applicable organization requirements.

Before delegation, provide the minimum useful packet:

| Field | What the receiving worker needs |
| --- | --- |
| Outcome and scope | Observable result, authorized project and actions; explicit exclusions |
| Current evidence | Relevant files/revisions, actual findings and known uncertainty |
| Ownership | Exact files/modules or read-only responsibility; other active owners |
| Dependencies | Stable contract/version and required predecessor status |
| Acceptance | Checks, expected behavior and evidence to return |
| Boundaries | Tool/access limits, secret handling, cost and release authorization |
| Return | Changed artifacts, checks/results, unresolved findings and next dependency |

The lead remains accountable for integration and communication. Workers can
exchange relevant findings through available channels; decisions that alter a
shared contract go back to its owner. Do not widen access merely to make a handoff
convenient. Claude outsider consultation receives only sanitized prose, never
this packet's repository paths, source, raw logs or private evidence.

At interruption or handoff, preserve a short checkpoint:

```text
Objective and accepted scope:
Current revision and changed surfaces:
Completed slices with evidence:
Pending/blocked slices and dependency:
Open findings and attempted repairs:
Next exact action and expected result:
Publication/deployment/sync status:
```

On resume, verify that the working tree, runtime and decisions still match the
checkpoint before using old approvals or results. Preserve concurrent user edits.
If a shared contract changed, invalidate only the affected consumers and evidence,
then resume at the earliest affected dependency rather than restarting everything.

Example: the API owner changes pagination from page numbers to cursors after a
consumer was reviewed. Mark that consumer's contract check stale, agree compatibility
or migration behavior, update its adapter, and repeat its boundary tests. Independent
copy or documentation work can continue; an old review cannot validate the new API.
