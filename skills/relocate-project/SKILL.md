---
name: relocate-project
description: Move or rename a project folder without orphaning its agent state. Use when the user asks to move, rename or reorganise a project or repo folder (e.g. "move X to ~/Projects", "rename this folder"). Claude Code keys saved memory, session history and project settings by the folder's path, and other tools and docs point at the old path, so a plain `mv` silently cuts the project off from all of it.
---

# Relocate a project

A project folder's path is a key in several places outside the folder:

- each Claude config dir (`~/.claude`, and any `~/.claude-*` with a `projects/` folder) stores the project's **memory and sessions** under `projects/<path with every non-alphanumeric character turned into ->`, and lists it in that config's `.claude.json` and `history.jsonl`;
- an agent harness such as T3 Code stores the project's root;
- docs, `CLAUDE.md` files and scripts mention the path.

After a plain `mv`, sessions in the new folder start with no memory, and the old notes sit unread under the old key.

## Steps

1. **Dry run.** Run the `relocate` script next to this file (resolve it from this skill's directory):

   ```bash
   "<this skill's directory>/relocate" OLD NEW --search ~/Projects --search ~/Work --search ~/dotfiles
   ```

   Pass as `--search` every root whose docs might mention OLD (the user's notes repo, dotfiles, sibling projects). Read the plan: the config folders it will rename (and whether any merge into an existing target), the `.claude.json` and history entries, and the files mentioning OLD. Check that nothing outside OLD is listed, then show the user the plan in two or three lines.

2. **Stop what runs from OLD.** A dev server, a watcher or another agent session with its working directory in OLD keeps the old path. Ask the user to close any session open there; this session must not have OLD as its working directory.

3. **Apply.** Same command plus `--apply`. It moves the folder, renames and merges the config folders without overwriting anything (a conflict stays in the old folder and is reported as "kept both"), rewrites `cwd` in the session files, updates `.claude.json` and `history.jsonl` (each backed up as `*.bak-relocate-<timestamp>`), and runs `git worktree repair` in each repo under NEW. A running Claude Code may rewrite its `.claude.json` from memory; if the dry run listed `.claude.json` keys for a config that is in use, re-run the script once that session ends.

4. **Point the harness at NEW.** In T3 Code: `t3_project_list`, find the project whose `workspaceRoot` (or a `trackedFolders` path) is OLD, and `t3_project_update` it to NEW. Other harnesses: update their project root the same way.

5. **Fix every mention** the script listed: replace OLD with NEW, or with a relative path when the file and the target now share a parent. Commit each repo's change separately. Then check relative Markdown links in NEW and in each file you edited still resolve.

6. **Resolve "kept both" conflicts**, if any: compare the two files, merge by hand, and only then remove the leftover old config folder (to the trash, never `rm`).

Done when: the script's last run lists no files still mentioning OLD (apart from history the user wants kept, such as dated logs), the harness opens the project at NEW, and a fresh session in NEW sees its memory.
