# Choose a probe that distinguishes causes

Use only the branch relevant to the failure. Tools, commands, retention, and
authority come from the target project; the examples below describe measurements,
not permission to mutate systems or collect additional personal data.

## Sensitive configuration and correlation

Ask a specific question such as "did this process receive the configured key?"
Measure an allowlisted boolean presence check, configured source/version, or
validation result at the relevant boundary. Compare effective nonsecret settings
with expected settings. If values must be compared, do the equality comparison
locally and emit only its boolean result. Avoid emitting secret hashes, prefixes,
lengths, raw environment dumps, authorization headers, cookies, or connection URLs.

Use the project's structured logger and approved fields for temporary probes.
An allowlisted synthetic record might be:

```json
{"event":"job_boundary","request_alias":"request-A","job_alias":"job-A","attempt":2,"phase":"commit_observed","build":"fixture-v2","credential_present":true}
```

Even request/trace IDs may be sensitive. Retain raw identifiers only in authorized
restricted evidence when necessary; use stable aliases in shared reports, preserving
correlation without disclosing credentials or customer data. Do not treat opaque
IDs as permission to fetch every associated payload. Never print a value first and
redact it afterward. Configure capture before execution and inspect excerpts before
sharing. Failed sanitization means omit the artifact and report the evidence gap.

## Browser reproduction and stale runtime

Record the actual route, environment, viewport if relevant, actor state, actions,
and expected/actual UI. Use a real browser and existing authenticated fixture when
authorized. Capture the failing response status and safe response shape, console
error category, DOM state, and current screenshot; avoid full HAR export by default
because it can retain session credentials and response bodies.

Compare page asset/build identity, request destination, server revision, service
worker controller/cache version, and feature/config version. Distinguish:

- server response is wrong;
- response is correct but client transformation/state is wrong;
- current assets are correct but this session loads stale assets;
- UI renders correctly but interaction, permissions, or persistence fails.

A clean isolated session is a discriminating probe when permitted; clearing all
user browser data is not. Preserve the failing session evidence before authorized
reloads. Correct source plus an old asset only supports a stale-runtime hypothesis
until a matched-version reproduction demonstrates the intended behavior. Do not
redesign a control to mask a stale deployment.

## Async work and partial failure

Write the relevant state transitions, for example:
`accepted -> enqueued -> claimed -> external effect -> committed -> acknowledged`.
Record which transitions are observed and which remain unknown. Request success,
queue acceptance, consumer execution, durable state, and final user-visible outcome
are different facts. Trace IDs may change across boundaries; use the documented
request-to-job mapping rather than guessing from nearby timestamps.

For timeouts and retries, first determine whether the previous attempt committed
or caused an external effect. A lost acknowledgment is not a rolled-back action.
Check the supported operation-status or idempotency record before any authorized
retry. Avoid replaying real payments, notifications, or destructive jobs to debug.
Use a synthetic sink or provider sandbox and confirm duplicate effects, retry
limits, cancellation, deduplication scope, and terminal error behavior as relevant.

Probe the boundary around the suspected loss of atomicity, not every component.
An isolated injection immediately after durable commit but before acknowledgment
can discriminate failed work from successful work whose acknowledgment was lost.
Do not infer exactly-once behavior from a single queue delivery or HTTP status.

## Timing and misleading passes

Distinguish a condition wait from a time-based contract. Wait for an observable
terminal state with a bounded deadline and useful failure evidence; increasing a
sleep merely hides a race unless elapsed time is itself the behavior under test.
Use controlled clocks/scheduling or barriers when supported, including failure and
cancellation paths. Check shared fixture ownership, parallel execution, ordering,
and cleanup when a test fails only in a suite. Keep the working control comparable.

Record the schedule/seed and runs that failed as well as those that passed. Match
probe duration and repetition to the suspected timing and risk, rather than using
a fixed test quorum. If a failure stops reproducing without a causal explanation,
report that result and the next measurement; do not claim a root-cause fix.
