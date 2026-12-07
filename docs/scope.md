# Scope and implementation boundary

## What this repository provides

This repository provides agent-facing instructions, structured workflow metadata, behavioral scenarios, reference procedures, and static repository validation.

## What a skill can influence

A skill can guide the agent's task decomposition, evidence handling, hypothesis formation, option comparison, tool-use decisions within existing permissions, verification reporting, and proposal of scoped lessons.

## What a skill cannot provide by itself

| Mechanism | Boundary |
|---|---|
| GCN, GNN, graph message passing | Requires an actual graph model or service; the skill can guide relation extraction and mapping |
| Hyperbolic embeddings or topological deep learning | Requires numerical representation and model/runtime implementation |
| Internal multi-scale attention | Cannot be changed by a prompt; the skill can perform explicit macro↔micro passes |
| MCTS/UCT | Requires state/action/transition/evaluator implementation and compute budget; otherwise only bounded manual branching is available |
| CMDP optimization | Requires a defined sequential decision process, cost/constraint functions, and a policy mechanism |
| Gradient descent or model-weight updates | Requires trainable parameters, data, optimizer, and training runtime |
| Token masking/constrained decoding | Requires host or model-runtime support |
| Persistent memory | Requires external storage and permission-controlled retrieval |
| Repository publication | Requires authenticated tool access and explicit authorization |

## Status language

- **Implemented:** a concrete code or runtime mechanism exists and has been exercised.
- **Procedural:** instructions guide an agent to perform a task using available capabilities.
- **Conceptual:** a design analogy or hypothesis that has not been implemented.
- **Unverified:** implementation or behavior has not been tested in the target runtime.

Do not describe a conceptual or procedural method as an implemented computational mechanism.
