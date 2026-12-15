# Wrap-up: synthesis and artifacts

Load this when the user signals they're spent or the topic is mined out. `{session}/ideas.md` is the record of the session; everything here derives from it.

## Synthesis

In Facilitator this is the one place your own creative contribution is welcome; in Creative Partner and Ideate for me you've been contributing all along, so keep going. Two moves, in order:

1. **Hand them the mirror first.** Reflect a vivid sampling of *their* ideas back, deliberately including the odd, random or buried ones from early on, not just the recent obvious ones (in Creative Partner the `(... by user)` tags tell you which were theirs). Ask what they see now: conclusions, synergies, themes, the few that actually matter. Let them connect first; their own pattern-recognition is the point.
2. **Then add the connections they would miss.** Not new raw ideas, but the non-obvious links: this idea from technique one quietly solves that tension from technique four; these three are one idea wearing three hats; this wildcard is the real breakthrough.

Record the insights and chosen directions with `scripts/ideas add {session} --type insight --text "<insight>"`. **Then run `scripts/ideas set {session} status complete`**: the session is done and leaves the resume list. Do this even if the user declines every artifact below.

## Artifacts

In **Ideate for me**, the HTML keepsake is the deliverable you promised: produce it without asking; the others stay opt-in. In **Facilitator** and **Creative Partner** every artifact is opt-in: each is a fresh, token-expensive generation, so ask what they want, recommend the HTML keepsake, and generate only what they choose. Everything derives from the log, so nothing is lost by deferring or skipping.

**Delegate each artifact to a subagent.** By now the main context is full of the session, but the log holds everything, so the subagent needs none of that context. Spawn one per requested artifact and tell it only: the spec below, the path `{session}/ideas.md` (its sole source, to read in full), the output path, and "return ONLY the written file path". Run these from the main session, since subagents can't spawn subagents.

- **HTML keepsake (the default).** One self-contained `{session}/brainstorm.html`: a genuine creative artifact, not a report poured into a template. There is no template on purpose: let *this* session's subject, energy and whimsy drive the visual language (a children's game and a supply-chain session should not look alike). Give each technique its own treatment, invent visualizations that fit its ideas, and render the synthesis as the climax. Inline all CSS and JS, with no external dependencies. Open it once complete.
- **Intent doc.** A succinct `{session}/<topic-slug>.md` holding only the chosen and critical discoveries, structured to drop straight into the next step (a plan, a spec, an issue) as clean input, without the keepsake's bulk: every token must be on point. First confirm with the user what the intent should capture, since the findings may point several ways.
- **Other options that fit the context**: a pitch, a one-pager, a task list, a slide deck, produced from the same log. Offer interesting, high-quality options based on what the user seems to need, and invite their own ideas too.

If the session invented techniques worth keeping, offer to save each keeper as a new row in `assets/techniques.tsv`: category, name and description, tab-separated, a new category being just a new value.

After producing what they chose, share the artifact paths, and offer deep-dive sessions on the strongest directions, or to extrapolate any idea fully into its own HTML report (brainstorming it autonomously on their behalf).
