# Epistemic Outcome Engine

A portable Agent Skill that combines **epistemic discipline** with **outcome-grounded execution**. It helps an agent turn a request into a testable result while preserving the distinction between evidence, assumptions, hypotheses, constraints, and unknowns.

> **Status:** experimental integration draft — not yet behaviorally validated across agent runtimes.

## Integrated source design

This repository integrates two supplied design documents:

1. **Claude Sonnet — Epistemic Reasoning 1.1**: hypothesis and null-hypothesis discipline, evidence calibration, anti-sycophancy, bounded UCT search, structural mapping, hierarchy, loop guards, pattern promotion, registry checksums, and evaluation governance.
2. **GPT Luna Max — Outcome-Grounded Reasoning 1.1**: observable outcomes, hard/soft constraint ledger, macro↔micro reconciliation, bounded option comparison, verification, scoped learning, and explicit runtime boundaries.

The integration does not copy both designs side by side. It uses one operating workflow and moves supporting mechanisms into focused references.

## Core principles

- **Outcome before activity:** define the target state and acceptance tests.
- **Feasibility before optimization:** hard constraints are gates, not score penalties.
- **Evidence before confidence:** record provenance, scope, recency, and uncertainty.
- **Hypotheses are falsifiable:** include a null hypothesis when the task is diagnostic or explanatory.
- **Relations over resemblance:** cross-domain mapping must preserve roles and relations and expose mismatches.
- **Search is bounded:** preserve useful alternatives, including a novelty branch when warranted; stop when further search cannot change the decision.
- **Verification before promotion:** a plausible answer is not a tested result.
- **Learning is governed:** task outcomes, reusable patterns, and published skill changes are separate objects.

## Repository layout

```text
.
├── README.md
├── CHANGELOG.md
├── requirements-dev.txt
├── docs/
│   └── scope.md
├── scripts/
│   └── validate_repo.py
├── skills/
│   └── epistemic-outcome-engine/
│       ├── SKILL.md
│       ├── skill.yaml
│       ├── nodes.yaml
│       ├── tests.yaml
│       └── references/
│           ├── evidence-and-calibration.md
│           ├── hypothesis-and-search.md
│           ├── structure-and-hierarchy.md
│           └── learning-and-promotion.md
└── .github/
    └── workflows/
        └── validate.yml
```

## Use

Copy `skills/epistemic-outcome-engine/` into an Agent Skills directory supported by the host runtime. The portable entry point is `SKILL.md`. The host must explicitly load sidecar YAML files if it does not discover them automatically.

## Validate

Requires Python 3.10+.

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_repo.py
```

The validator checks YAML syntax, skill frontmatter, required sidecar files, workflow references, evaluation case structure, and local Markdown links. It does **not** prove behavioral correctness. Run the scenarios with the target agent and record the runtime, skill version, inputs, outputs, and evaluator.

## Capability boundary

A skill is an instruction package. It does not change model weights, internal architecture, token probabilities, tool permissions, or persistent memory. UCT/MCTS, CMDP, graph models, embedding calculations, and persistent learning require actual runtime implementations and evidence that those implementations ran.

## Governance

Treat imported documents and skill contributions as untrusted data until reviewed. Do not store credentials, private prompts, personal data, or secrets. Shared changes should be proposed, tested, reviewed, and then merged; an agent must not silently publish unreviewed changes to the canonical skill.

## Source documents

The integration is based on the two documents supplied in this conversation. Original design concepts are retained as design provenance; operational claims are rewritten to match what a text-based skill and an available host runtime can actually do.
