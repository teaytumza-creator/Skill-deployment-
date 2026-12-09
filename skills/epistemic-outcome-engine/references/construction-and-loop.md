# Construction and the loop

Adapted from the construction, loop, and belief references of the
[`invariance`](https://github.com/teaytumza-creator/invariance) repository's
`synthesis` skill, and merged into this engine's integrated workflow.

## Construction protocol

Construction is a triggered fallback, not a default. It fires when the feasible
set is empty — no candidate satisfies the hard constraints — or when every
existing option fails a gate. It does not fire because building feels more
impressive than copying.

1. **Confirm the emptiness.** State what was searched, where, and why each
   candidate failed. An unexamined emptiness usually hides the candidate that
   already worked somewhere else.
2. **Check for collision.** If two hard constraints cannot both hold, report
   the collision and ask what may change. No construction repairs a
   contradiction. A candidate that silently breaks a constraint is a rejected
   candidate, not a creative one.
3. **Build from the mould.** Constraints are the mould; observations are the
   chisel. Build three to five candidates that differ in mechanism, not in
   wording. For each: how it reaches the outcome, what it depends on, what it
   trades away.
4. **Attach the kill test.** The cheapest observation that would show the
   candidate fails. A candidate with no kill test is a hope.

A built answer is not a found answer. It carries its construction with it:
which constraints shaped it, which observations moved it, and what would kill
it. Hide any of the three and a guess is wearing a result's clothes.

## The written turn

When the task involves action under arriving observations, run each turn as
four written parts plus a close:

- **Observe** — only facts that arrived: a tool result, a measurement, a
  reply. Interpretation waits for orient. "Nothing arrived" is recorded as
  exactly that; it is a result, not a failure.
- **Orient** — which hypotheses and candidates those facts favour, and why.
  Name the hypothesis that would be embarrassed by the observation.
- **Decide** — the cheapest discriminating action, or the reason there is
  none. An expensive action that cannot distinguish hypotheses is decoration.
- **Act** — do it if authorised, in scope, and checkable afterwards. If
  execution is unavailable, deliver the reproducible test plan instead of
  implying it ran.
- **Close** — belief before, what arrived, belief after.

A turn that produces no new observation, test, action, or decision is not a
turn. State the missing observable outcome and the blocker instead of
repeating analysis as progress.

## Belief updates without invented numbers

Update in the direction the evidence pushes, in proportion to how surprising
it was under each live hypothesis. The qualitative scale is low, medium, or
high, with one reason. Never invent decimals.

Rules of the update:

- The update's size follows the surprise: evidence that every live hypothesis
  predicted moves nothing; evidence only one of them predicted moves a lot.
- Keep at least two ranked hypotheses alive while material uncertainty
  remains. The ranking is a working belief, not a verdict.
- Collapse to one hypothesis only when the separating evidence is in.
- Record only observations that actually happened. If nothing moved, say so —
  "nothing moved" is a result.

This is a Bayesian discipline in the direction of its logic — prior belief,
evidence, revised belief — but it does not compute posteriors. The names are
honest only while every update's direction and size are traceable to stated
evidence.

## Boundary

A skill does not run a scheduler, and it does not compute posterior
probabilities. The loop, the construction trigger, and the belief update are
disciplines for writing. A claim that they executed as mechanisms is false.
