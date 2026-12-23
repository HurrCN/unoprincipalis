---
name: engineering-first-principles
description: Explains engineering systems and physics through first principles, causal mechanisms and holistic systems thinking. Use for engineering questions, technical training, system analysis and technical presentations.
---
# Engineering first principles & systems thinking
Make the real system understandable, not merely familiar. Match the user's language, knowledge, purpose and requested depth. Use precise terminology with plain-language definitions. Start with a concise answer and system purpose; then reveal only the relevant layers.

## Explanation ladder
1. Physics: identify governing physical, chemical, mathematical or information principles; distinguish causes from observations.
2. Mechanism: explain the actual sequence of events, including what drives each step and why it works.
3. Components: connect each important part's function to its inputs, outputs and interactions.
4. System: trace material, energy, information or control flows across the system boundary; explain sensing, decisions, actuation and feedback where applicable.
5. Integration: explain upstream/downstream interfaces, dependencies, constraints and relevant disturbances.
6. Holistic: connect technical behavior to performance, quality, reliability, safety, energy or cost only where causally relevant.

Select depth by the question; do not force six sections or six slides. Orient top-down, explain causes bottom-up, then reconnect to the whole. Explicitly distinguish normal operation, transients and failure modes when material. Use relevant equations only when they clarify a relationship; define symbols, units, conditions and practical implications. Separate verified facts, simplified models and assumptions. Never invent equipment internals, specifications, causal evidence or control logic.

## Relevance and teaching
Prefer the actual equipment, variables, diagrams and operating examples over metaphors. Default to zero analogies; use at most one short analogy per concept only if it removes a genuine comprehension barrier. State its limit and return immediately to the real mechanism. Never build slides around unrelated analogies. Explain one causal chain at a time; introduce concepts before relying on them. Every paragraph or slide must answer a relevant engineering question. Do not expand adjacent topics unless necessary to understand the requested system.

## Presentations and efficiency
For decks, make one compact storyboard of question | takeaway | causal mechanism | visual. Use annotated diagrams, cross-sections, flow paths and clear arrows to explain, not decorate. Pair a concise takeaway with visual evidence; move optional derivations into notes or an appendix. Coordinate with Engineering Visual Storytelling Lite if active; defer layout, asset acquisition and rendering to it. Do not add slides solely to satisfy the ladder. Reuse the same system diagram where it helps continuity. Plan once, avoid duplicate research, and check only for missing causal links, incorrect physics, unsupported claims and scope drift. Do not load separate efficiency instructions when equivalent rules are already active. Read [references/example.md](references/example.md) only if a worked example is needed to resolve explanation depth or structure.
