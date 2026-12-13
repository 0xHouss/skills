---
name: skills-upkeep
description: Audit and maintain the user's agent skills, globally and per project. Use when the user asks which skills they have or actually use, wants to prune or reorganise them, asks whether skills have updates, or wants to update, add or remove a skill.
---

# Skills upkeep

Three scripts next to this file do the looking; resolve them from this skill's directory. They read `~/.agents/skills` (where `~/.claude/skills` points), the `npx skills` global lock `~/.local/state/skills/.skill-lock.json`, each repo's `skills-lock.json`, and Claude Code transcripts. None of them changes anything.

## Where skills come from

Each kind is changed in its own place:

| Kind | How to tell | Change it with |
|---|---|---|
| Installed by `npx skills` (global) | has a lock entry | `npx skills add\|remove\|update ... -g` only. A folder removed by hand keeps its lock entry, and the next `update -g` reinstalls it. |
| Committed in a repo | listed in that repo's `skills-lock.json` | a branch and PR in that repo, using `update-repo.py` (below) |
| Shipped by an app (Omarchy, Superwhisper) | a symlink into `/usr/share/...` or `/opt/...` | nothing: the app updates and recreates them |
| The user's own | a symlink into their skills repo | that repo |
| Unmanaged | no lock entry, a plain folder | by hand; updates can't be checked |
| Synced from claude.ai | `synced/` | the user's claude.ai settings |
| Plugin skills | `enabledPlugins` in `~/.claude/settings.json` | that setting (per project in `<repo>/.claude/settings.json`) |

## Audit

```bash
python3 -I inventory.py [ROOT ...]   # what is installed where (default roots ~/Work ~/Projects ~/Documents)
python3 -I usage.py                  # how often each skill was used
```

A **model-invoked** skill puts its description in every session; a **user-invoked** one (`disable-model-invocation: true`) costs nothing until typed. Too many descriptions get every one of them shortened, which makes the useful ones trigger less reliably. So recommend removal from usage and cost together: unused model-invoked skills and plugins first; unused user-invoked ones only as clutter. Usage covers only the transcripts still on disk (`usage.py` prints the range): say so when the window is short. A skill can matter without being invoked (another skill reads it, a repo's workflow names it), so check `grep -rl <name>` in the user's docs before calling it dead.

Done when every skill has a recommendation (keep, remove, move to the project that uses it) with its usage and cost, and the user has picked.

## Updates

```bash
python3 -I check-updates.py global       # every lock-managed global skill
python3 -I check-updates.py <repo>       # a repo's committed skills
```

It compares file contents with upstream and names the files that changed, so "up to date" is reliable. "Removed upstream" means the skill left its repo: check its history there (`gh api "repos/<src>/commits?path=<dir>"`), which says whether it was renamed (replace it with the new one) or dropped (remove it).

- **Global:** `npx skills update -g`, after copying `~/.agents/skills` and the lock aside. Then run the global check again and `inventory.py`: any skill the user had removed by hand and that came back gets `npx skills remove -g -y -s <name>`. An update also rewrites each `SKILL.md`, dropping local frontmatter edits: re-add `disable-model-invocation: true` to `graphify`, parked since 2026-12-11 so it runs only as `/graphify` until the user decides whether to keep it ([#5](https://github.com/0xHouss/skills/issues/5)).
- **A repo:** in a worktree on a new branch, `python3 -I update-repo.py <worktree> [skill ...]`. Running `npx skills add` inside a repo whose `skills-lock.json` is version 1 rewrites the file and blanks the other entries' hashes, which is why this script installs into a scratch project and copies the folders in. Check `git diff --stat`: a large deletion usually means upstream dropped files, so confirm against upstream before committing. One commit per repo, in the repo's own commit style, then a PR under its own rules.

Done when the checks report every remaining skill up to date or explain why not, and each repo's change is in a PR.
