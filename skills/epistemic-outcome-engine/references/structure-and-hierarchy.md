# Structural mapping and multiscale representation

## Relation over surface resemblance

When transferring a mechanism across domains, compare roles and relations rather than names or superficial attributes.

Represent each domain with:
- entities;
- attributes;
- relations;
- relation dependencies and higher-order relations;
- boundary conditions.

Create a mapping between source and target entities. Check whether the mapped relations preserve their roles and arguments. Record unmatched entities, unmatched relations, and important differences.

## Mapping workflow

1. Define source and target domains.
2. Extract entities, attributes, and relations separately.
3. Propose an entity mapping; avoid mapping multiple distinct source entities to one target entity without justification.
4. Match first-order relations.
5. Match higher-order relations only when their argument relations have already been mapped.
6. Record structural matches and mismatches.
7. Derive a prediction from the mapping.
8. Test the prediction in the target domain; reject or revise the mapping if it fails.

A text-based structural score may be used as a heuristic only when its matching rules and weights are explicit. It is not a proof of graph isomorphism. Embedding or cosine similarity is a surface/retrieval signal and cannot establish structural equivalence.

## Macro and micro passes

- Macro: define system boundary, goal, major dependencies, and expected outcome.
- Micro: enumerate relevant entities, actions, resources, observations, and tests.
- Reconcile: each major macro claim should cite supporting micro items; contradictory micro observations must trigger model revision or a documented exception.

## Hierarchy

A practical representation can use:
- L0: goal and acceptance criteria.
- L1: necessary subgoals or conditions.
- L2: actions, observations, and tests.

Every L2 item should support an L1 item; every L1 item should support L0. This is a planning aid, not a claim about the model's internal representation.

## Heuristics

A heuristic prioritizes investigation; it does not prove a claim. State what it measures, its direction, and what it omits. Record important pruned branches so later counter-evidence can reopen them.
