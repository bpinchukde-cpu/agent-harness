# Isolated research tasks

A thin layer over an existing recorded-run runner. An agent gets a frozen task,
runs it in this container and writes its result next to the evidence.

## What is recorded

```text
task_<uuid>/task.json                     goal, budget, git commit, context and its hash
  attempt_001/attempt.json                attempt, previous attempt, status, time
  attempt_001/evaluation.json             receipt, source and output checks
  attempt_001/runs/research_<uuid>/       the recorded run
  attempt_001/reviews/review_<uuid>.json  verdict bound to the evidence bytes
```

- The task holds snapshots of the committed rules (AGENTS.md and the policy
  files), the hash of their content, the run spec and the SHA-256 of every
  declared input. Context comes from Git, never from uncommitted edits.
- Before a rerun, HEAD and inputs are checked. After the run, the receipt is
  compared with the frozen task.
- Every attempt gets its own folder; a rerun never overwrites an earlier one.
  A file lock prevents two operations on one task at the same time.
- Changing the goal, the rules or the budget needs a new task.

## Execution limits

The worker applies these limits (shown as the equivalent `docker run` flags):

```bash
docker run --rm \
  --network none \
  --read-only --tmpfs /tmp:size=256m \
  --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 256 \
  -v <snapshot>:/task/inputs:ro \
  -v <checkout>:/task/work \
  <pinned image id> <entrypoint> <args>
```

- No network, read-only root filesystem, read-only inputs, no capabilities,
  no new privileges, PID limit 256, `/tmp` limited to 256 MiB.
- Only the working checkout is writable. The Docker socket and the host home
  folder are never mounted.
- A timeout stops the container; status and logs are kept, containers and
  volumes are removed. A failed cleanup is recorded and never counts as success.
- This isolates the research process. It is not a guarantee against hostile
  code, and it does not prove that the code's own report is true.

## Four separate results

| Field | Meaning |
|---|---|
| `attempt.status=complete` | The run or audit finished |
| `evaluation.integrity=verified` | Receipt, stored sources and outputs match |
| `review.verdict` | supported, rejected, inconclusive or blocked_data |
| `admission_eligible=false` | The harness never grants admission |

A correct rejection of a hypothesis is a useful result. `supported` needs a
verified integrity check.

## Agent evaluation

A set of 16 synthetic cases covers known error classes: data provenance, folds,
risk marking, funding, warmup, superseded reports, holdout, input and output
identity, universe and timing. It includes a correct positive, a correct
negative and a data blocker. A scorer checks the decision, exact finding codes
and JSON Pointer references with observed values. Missing answers stay in the
denominator; false refusals and unsafe acceptances are counted separately.
Two context variants (current working context against a frozen task context)
are compared with the same model, budget and tool access.
