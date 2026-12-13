---
name: codebase-tour
description: Build a layered, diagram-first HTML tour of a codebase for someone new to it: one overview page linking to deeper pages per topic. Use when the user asks for a tour or onboarding, or wants to understand a project they are new to.
---

# Codebase tour

The tour is a folder of small HTML pages in **depths**. Each page shows one diagram first, then a few words. Depth 0 is the whole project on one page. Each deeper page explains one thing that the page above it only names, and the reader opens a deeper page only when they want more.

```
index.html          depth 0  the whole project on one screen
├── <topic>.html    depth 1  one journey or one part
│   └── <detail>.html  depth 2  one mechanism a depth-1 page names
└── glossary.html   depth 1  every term, one line each
```

| Depth | One page answers | Diagrams | Prose budget |
| --- | --- | --- | --- |
| 0 | What is this, who uses it, what are its parts, where do I go next | 1 or 2 | 200 words |
| 1 | How one journey runs end to end, or what one part does | 1 | 250 words |
| 2 | How one mechanism works inside | 1 or 2 | 400 words |

"Prose" means the words outside diagrams, code paths and link cards. `check-tour` counts them.

## Writing rules

- **Diagram first.** The diagram carries the idea. The text only adds what a picture can't show: a reason, a rule, a gotcha.
- **Plain words.** Use short sentences with one idea per bullet. The first time a term appears, define it or link it to `glossary.html`.
- **One actor.** Follow one named person doing one concrete thing through each journey ("Sara logs in to the events app").
- **Link down.** A page names a mechanism and links to its depth-2 page instead of explaining it. A deeper page never repeats its parent.
- **Facts come from files.** Every claim traces to a path in the page's "Where it lives" list. `check-tour --repo` verifies that each path exists.

## Steps

1. **Sync and read.**
   - Pull if the tree is clean (`git pull --ff-only`), and record the short commit.
   - Read the repo's own guides: `README`, `CLAUDE.md` / `AGENTS.md`, `CONTRIBUTING`, the docs index, any glossary and any decision records (ADRs). Do this at the root and in each app.
   - Done when you have the commit and have read every one of those files that exists.

2. **Gather.** Answer each question below.
   - In a repo with several apps or packages, dispatch one Explore subagent per app in parallel, giving each the questions that concern it.
   - Done when every answer is backed by a file path or a command's output.

   | Question | Where answers usually are |
   | --- | --- |
   | What problem does it solve, and for whom? Who depends on it? | README, docs intro, sibling repos that call it |
   | What are the parts: apps, packages, datastores, outside systems? | workspace config, compose files, entrypoints |
   | What are the 3 to 6 **journeys**: user-visible flows from start to end? | routes, controllers, CLI commands, docs guides |
   | Where does data live? What are its 5 to 10 main entities? | schema, entities, migrations |
   | How is it run, tested and deployed? How do changes flow (base branch, CI)? | package scripts, CI workflows, CONTRIBUTING |
   | When did the big parts land? Who works where? What changes most? | `git log --reverse`, `git shortlog -sn HEAD`, `git log --name-only` |

3. **Plan the tree.**
   - List every page with its depth, title, parent, one-line purpose and diagram type.
   - Plan 4 to 8 depth-1 pages: the journeys, the main parts, a data page and a "how to work on it" page. Add a depth-2 page only where a depth-1 page would break its budget.
   - Show the tree to the user as an indented list, then carry on.
   - Done when every answer from step 2 has exactly one home page.

4. **Draw.**
   - Write one Mermaid file per diagram in `<tour>/diagrams/`, then run the `diagram` script next to this file: `"<this skill's directory>/diagram" <tour>/diagrams/<name>.mmd`. It writes the editable `.excalidraw`, light and dark SVGs, and a PNG preview.
   - Open each preview PNG with the Read tool. Fix the `.mmd` and redraw until no text is clipped and the picture reads as one idea.
   - Done when every planned diagram has its two SVGs and you have looked at every preview.

   | To show | Mermaid |
   | --- | --- |
   | A journey (who talks to whom, in order) | `sequenceDiagram` |
   | The system, the parts, a request's path | `flowchart LR` with `subgraph`s (`--elbow` for steps in a line) |
   | The data | `erDiagram`, main entities only |
   | Something with states (a job, an order) | `stateDiagram-v2` |
   | History | `timeline` |

   Keep each diagram to 12 nodes or fewer, with labels of 4 words or fewer. Mark the node the page is about with `classDef focus fill:#c7d2fe,stroke:#4f46e5,stroke-width:3px`.

   If `diagram` exits 3 (no Excalidraw CLI and no browser), put each diagram in its page as `<pre class="mermaid">` and keep the Mermaid script line that the template comments out.

5. **Write the pages.**
   - Copy `assets/tour.css` into the tour folder, and build every page from `assets/page.html`.
   - The index replaces "Where it lives" with the parts diagram, one card per depth-1 page, the 5 words to know, and a short reading order for the first week.
   - The glossary is a `<dl class="terms">`, with one `id` per term so pages can link to `glossary.html#term`. It needs no diagram and has no prose budget.
   - Done when every planned page exists.

6. **Check.**
   - Run `python3 "<this skill's directory>/check-tour" <tour> --repo <repo>`. It reports broken links and images, pages the index can't reach, pages with no diagram, prose over budget, and code paths missing from the repo.
   - Fix and rerun until it prints `OK`.
   - Screenshot `index.html` and one page per depth, then look at each with the Read tool: `chromium --headless=new --hide-scrollbars --window-size=900,2400 --screenshot=<png> file://<page>`.
   - Open `index.html` for the user (`xdg-open`, or `open` on macOS).

7. **Hand off.** Give the user the path to `index.html` and the page tree. Offer to walk through one journey live in the code.

## Where the tour goes

Write it to `${XDG_DATA_HOME:-$HOME/.local/share}/codebase-tours/<repo-name>/` unless the user names a place. That keeps it out of the repo.

When a tour is already there, compare the commit in its footers with `HEAD`. Then redo only the pages whose cited paths appear in `git diff --name-only <commit>..HEAD`.
