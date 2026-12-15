# Converging: narrow and decide

Load this when divergence is spent and the user wants to narrow the field, or asks to decide, prioritise, pick or make it real. Every technique in the library is divergent (it generates); this is the deliberate opposite phase, and keeping the two apart is the point: premature judgment is what kills good ideas. `{session}/ideas.md` is the record; everything here works from it.

**The stance holds.** In **Facilitator** you run the convergence *on the user's verdicts*: you structure and prompt, they judge, and the ranking is theirs. In **Creative Partner** you weigh in too, each call logged by author. In **Ideate for me** you converge yourself and show the result, then offer to keep going.

## How to run it

First, reflect the field back: pull the live candidates from the ideas log (the odd and buried ones too, not just the recent obvious ones) so there's a concrete set to work on. Then pick **one** convergence move that fits the goal and name it (your choice, not a menu for the user). Run it to a result, log the outcome, and stop when a clear short-list or single direction emerges.

Pick by what the decision needs:

- **Affinity Clustering**: when there are many scattered ideas. Group them into themes, name each cluster, and surface the through-line. Often the right *first* move, to turn a pile into a handful.
- **Impact–Effort**: when the goal is action. Place each candidate on impact vs effort; harvest high-impact, low-effort first, park the rest.
- **NUF Test**: when novelty matters. Score each New, Useful and Feasible (1–10 each); the totals expose the quiet winners and the dazzling-but-doomed.
- **Forced Ranking / Dot Vote**: when you just need a ranked top-N. Make the ideas compete, no ties (a literal dot vote when it's genuinely a group).
- **PMI (Plus / Minus / Interesting)**: when one strong candidate needs pressure-testing before commitment. List its pluses, minuses and the merely interesting, then judge.
- **MoSCoW**: when scoping a build. Sort into Must, Should, Could, Won't-this-time.

Log the surviving directions and the reasoning with `scripts/ideas add {session} --type decision --text "<one-line gist>"` (with `--by` in Creative Partner). Two or three moves chained is fine (cluster, then score the clusters); more is usually over-processing.

## Then finalize

Once a short-list or direction is settled, load `references/finalize.md` and run it: synthesis, `status: complete` and the artifacts build on the decisions you just logged. Convergence narrows; finalize captures and ships, and sets `status: complete` itself.
