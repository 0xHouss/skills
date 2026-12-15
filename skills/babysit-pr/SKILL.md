---
name: babysit-pr
description: Babysit a pull request through CI and review until it merges. Use when the user asks to babysit or watch a PR, or to see one through to merge.
metadata:
  credits:
    skill: babysit-pr
    author: Theo Browne
    url: "https://github.com/t3dotgg/tstack/blob/main/skills/babysit-pr/SKILL.md"
---

# Babysit PR

## Reading the PR

`pr-state`, next to this file, prints the PR's merge state, failing checks,
open review threads waiting on the author, and reviews and comments from
others since the head commit. Resolve its path from this skill's directory and
pass the PR's URL. It works from any folder.

If a T3 Code PR tool (`pull_request_read`, `pull_request_respond`,
`pull_request_merge`) fails with "no recognised remote", which happens in a
project folder holding several repos (pingdotgg/t3code#45382), use `pr-state`
and `gh -R <owner>/<repo>` for the rest of the session.

## Start

1. Read the whole conversation once (`gh pr view <url> --comments`), and the
   repo's `CLAUDE.md`, `AGENTS.md` or `CONTRIBUTING.md` for its branch and
   merge rules.
2. Handle everything already waiting (below). Done when `pr-state` shows no
   failed checks and no threads waiting on the author, or each remaining one
   is with the user.
3. Watch the PR: `watch_pull_request` with the PR's full `url` and
   `until: "merged"`, then end your turn. Review can take hours or days, so
   the watch lasts until the PR merges or closes.

Outside T3 Code there is no watcher. Handle what is waiting, report where the
PR stands, and say that watching it needs a T3 Code thread.

## On each wake

Run `pr-state`. If nothing needs action, end the turn silently. Otherwise
handle it; the wake is done by the same test as Start step 2.

### Failed checks

A failure caused by the PR's code is a fix. A flake (network, runner, a test
that passes on rerun) gets one rerun; a second failure counts as real.

### Reviewer feedback

Verify each point against the code before acting. Then sort it:

- **Obvious:** the reviewer names a concrete problem and the fix stays
  inside the PR's goal. Fix it, run the repo's checks, commit, push, and reply
  in the thread with what changed and the commit. For example, a reviewer
  shows that a URL setting accepts a query string, which breaks the URLs
  built from it: refusing such values is obvious.
- **Changes the logic or the PR's direction:** a different approach, a new
  behaviour, a bigger scope. Stop: `unwatch_pull_request`, then tell the user
  what the reviewer asked, what the change would be, and what you'd do. Once
  they decide, make the change, push, reply, and watch again.
- **You disagree with the reviewer:** same as above. Draft the reply and let
  the user decide: every pushback goes to the user first.

Leave resolving a thread to the reviewer who opened it.

When a fix changes what the user sees, add before/after screenshots to the
reply with the `file-upload` skill.

### Base branch

The base is the PR's own base branch, often not `main`. When `pr-state` shows
`BEHIND` or `DIRTY`, or the base gained commits touching this PR's files,
update the branch the repo's way, found in this order:

1. its contributing guide or agent docs, if they say how;
2. its recent PRs: `pr-state --update-style <url>` counts how many merged the
   base in and how many were force-pushed (rebased). Follow the clear
   majority;
3. otherwise, merge the base in.

## Replying on GitHub

Comments go out as the user and read as theirs, with no AI attribution of any
kind.

- Lead with the conclusion: what changed, or the answer.
- Cite the commit, the file and line, or the check.
- Keep verified facts apart from judgment.
- Check the whole comment for secrets, tokens and private details first.

Reply in a review thread with
`gh api repos/<owner>/<repo>/pulls/<n>/comments/<reply-to id>/replies -f body=...`,
and on the PR itself with `gh pr comment`.

## Merging

Whoever runs the project merges the PR. Merge it yourself only when the user
explicitly asked you to, and only once checks are green on the head and:

- a reviewer approved it, or
- nobody reviews this repo and the user owns it (its owner is the `gh` user).

Merge the way the repo's docs say, then do their after-merge steps.

## End

- **Checks green, waiting on review or on the maintainer's merge:** keep
  watching.
- **The PR merged or closed:** report it.
- **Another PR makes this one obsolete:** `unwatch_pull_request`, report it,
  and ask before closing.
- **Handing back early** (a question for the user): `unwatch_pull_request`
  first.
