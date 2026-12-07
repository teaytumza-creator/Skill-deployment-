# Hypothesis design and bounded search

## Hypothesis protocol

For diagnosis, causal explanation, and uncertain prediction:

1. Define the outcome to explain.
2. Generate competing explanations that differ in a testable way.
3. Include a null or baseline hypothesis when meaningful.
4. For each hypothesis, write a prediction and a potential falsifier.
5. Identify confounders, hidden variables, and data gaps.
6. Select the lowest-cost test that best distinguishes the hypotheses.
7. Update the ledger from the observed result; do not rewrite the observation to fit the hypothesis.

Not every request needs multiple hypotheses. Use this method when the problem actually has competing explanations.

## Feasibility before ranking

A candidate that violates a hard constraint is infeasible. Do not allow a high score on another dimension to compensate for that violation.

For feasible options, a qualitative comparison can include:
- fit to the target outcome;
- evidence quality;
- dependency and assumption load;
- residual risk;
- cost and time;
- reversibility;
- information value of the next test.

Avoid invented weights. If numeric scoring is useful, document the scale, evidence basis, and calibration status.

## Bounded exploration

Use a small initial candidate set and expand only when the expected value of new information justifies it. Preserve a novel alternative when it is feasible and has meaningful information value, especially when conventional options share the same assumption.

Stop when acceptance tests pass, no feasible candidate remains, new search is unlikely to change the decision, the declared budget is exhausted, or user input is required.

## UCT/MCTS boundary

UCT selection is commonly expressed as:

`UCT = W_i / N_i + c \sqrt{\ln(N_parent) / N_i}`

This equation describes a selection rule; it does not mean a language model has executed tree search.

A real scripted search needs:
- explicit state representation;
- legal action generation;
- transition function;
- hard-constraint evaluator;
- rollout or state evaluator;
- stopping condition and compute budget;
- logging sufficient to reproduce the run.

If any critical component is missing, use manual bounded option comparison and label it as such. Do not report an MCTS result.

## Loop guard

Track whether a new round adds evidence, changes a test, performs an action, or changes a decision. If none changes, stop and state:
- what is already known;
- what remains unknown;
- which options were rejected and why;
- what new evidence or decision would unlock progress.

Reframing must preserve the user's underlying goal and hard constraints. State the changed assumption and the new test.
