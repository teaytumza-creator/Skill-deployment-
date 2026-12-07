# Learning, provenance, and promotion governance

## Separate three objects

1. **Task record:** what happened in one run, including inputs, evidence, actions, outputs, and failures.
2. **Reusable pattern:** a scoped candidate extracted from one or more task records.
3. **Published skill change:** a reviewed modification to shared instructions or supporting files.

A task record is not automatically a reusable pattern. A reusable pattern is not automatically a published skill.

## Suggested lifecycle

| State | Meaning | Minimum evidence |
|---|---|---|
| candidate | A pattern may be useful | One documented run with scope and limitations |
| verified | Pattern survives distinct cases | At least two meaningfully distinct inputs and at least one tested failure case |
| procedure | Reproducible by another operator | Clear input/output contract, repeatable steps, acceptance tests, reviewer approval |
| prototype | Used in a real workflow | Logged outcome, known risks, and rollback or fallback path |
| deprecated | No longer recommended | Reason and traceability retained |

These are starting governance rules, not universal scientific thresholds. Adapt them to domain risk and evaluation quality.

## Evaluation discipline

- Separate development cases from held-out evaluation cases.
- Include positive, negative, boundary, and adversarial cases.
- Compare against a baseline when claiming improvement.
- Record the runtime, model/version where available, skill commit, configuration, test input, expected behavior, actual behavior, and evaluator.
- Do not use a single success or agent consensus as proof of generality.
- If failures emerge in a new domain, narrow the scope or demote the pattern.

## Shared repository governance

Use a propose → test → review → merge → version → distribute workflow.

- Keep provenance and change history.
- Require review for changes to hard constraints, privacy rules, authorization boundaries, and loop guards.
- Do not store secrets, private prompts, or unnecessary personal data.
- Do not write directly to the canonical branch unless repository policy explicitly authorizes it.
- Keep a rollback path for promoted changes.
