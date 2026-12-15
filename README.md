# skills

Agent skills for an [Omarchy](https://omarchy.org/) desktop — Arch Linux,
Hyprland, `omarchy-shell`.

These skills shell out to `omarchy` commands and read files under
`/usr/share/omarchy/`. **They need Omarchy to be installed**; on any other
distro they will not work — except `discord-notify`, which only borrows
Omarchy's agent icons and degrades to no icon without them, and
`relocate-project` and `skills-upkeep`, which need only Python 3 (and `gh` and
`npx` for the second), and `codebase-tour`, which needs Python 3 and draws with
the Excalidraw CLI and a Chromium-family browser when they are there,
`file-upload`, which needs `gh` 2.99 or later, `babysit-pr`, which needs
Python 3 and `gh` and watches through T3 Code, `reverse-teach`, which
needs nothing at all, and `brainstorm`, which needs only bash.

## Install

```bash
npx skills add 0xHouss/skills
```

That installs to whichever agents you pick — Claude Code, Codex, OpenCode,
Cursor, Gemini CLI and [70+ more](https://github.com/vercel-labs/skills).
Pick one skill, or target one agent:

```bash
npx skills add 0xHouss/skills --skill omarchy-notify
npx skills add 0xHouss/skills -a claude-code -g
```

## Skills

| Skill | What it does |
| --- | --- |
| [`omarchy-notify`](skills/omarchy-notify) | Lets an agent session reach you by desktop notification when you are not watching it, branded with that agent's own icon. |
| [`discord-notify`](skills/discord-notify) | The same, over a Discord webhook, so a session can reach you when you are away from the machine. **Needs [a webhook URL](#setup)** — it is the one skill here with setup. |
| [`relocate-project`](skills/relocate-project) | Moves or renames a project folder and carries the agent state keyed by its path: Claude Code's memory and sessions in every config dir, `.claude.json` and history entries, git worktrees. Lists every file still mentioning the old path. Dry run by default. Needs Python 3. |
| [`skills-upkeep`](skills/skills-upkeep) | Audits the agent skills installed globally and in each project (source, usage from transcripts, context cost), checks them against their upstream repos file by file, and updates a repo's committed skills without rewriting its `skills-lock.json`. Needs Python 3, `gh` and `npx`. |
| [`codebase-tour`](skills/codebase-tour) | Builds a layered, diagram-first HTML tour of a codebase for someone new to it: one overview page linking to a page per journey or part, and detail pages below those. Draws hand-drawn diagrams from Mermaid with the Excalidraw CLI, in light and dark, and checks links, word budgets and that every cited path exists. Run it with `/codebase-tour`: agents never start it on their own. Needs Python 3; uses `excalidraw` (or `npx`) and Chromium when present. |
| [`reverse-teach`](skills/reverse-teach) | Flips the usual roles: you teach a topic to the agent, which plays a curious student and keeps asking questions (why, how, what if, give me an example) until you hit the edge of what you understand. Ends with a debrief of what you explained well, your gaps and what to read next. |
| [`file-upload`](skills/file-upload) | Attaches before/after screenshots and screen recordings to a GitHub PR, issue or comment as evidence, uploaded by `gh --attach` to GitHub's own storage: no other host, no browser. Covers capturing the "before" from the base branch, framing the pair alike, video conversion and size limits, and checking the rendered result. From an idea of Theo Browne's. Needs `gh` 2.99 or later. |
| [`babysit-pr`](skills/babysit-pr) | Sees a pull request through CI and human review to its merge: fixes real check failures, applies obvious review fixes on its own and brings logic changes and disagreements to you first, keeps the branch current the repo's way, and merges only when you asked. Its `pr-state` script reads a PR in one call from any folder. Adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack). Needs Python 3 and `gh`; watching needs T3 Code. |
| [`brainstorm`](skills/brainstorm) | Runs a brainstorming session that pushes far past the obvious: you pick a stance (the agent only asks questions, trades ideas with you, or ideates alone) and techniques from a library of 108 in 13 categories, through a picker page or in chat. It aims past 100 ideas, switches technique to shift angle, logs every idea to `ideas.md` in `~/Documents/Brainstorms/<project>/<topic>/` (outside any repo) so a session can be resumed, converges only when you ask, and ends with a one-off HTML keepsake. Adapted from [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD)'s `bmad-brainstorming` (MIT), without the BMAD setup. Needs only bash. |

## omarchy-notify

You run several agent sessions at once and cannot watch them all. This skill
gives a session a way to take your attention back — when it finishes long work,
when it is blocked waiting on you, or when it hits something that changes what
you should do next. The skill carries a deliberately high bar for interrupting,
so sessions stay quiet until it matters.

The agent writes the headline and description. It does not pick the icon: the
`notify` script identifies which agent is running it by walking up the process
tree, and brands the notification itself, so a Codex notification looks like
Codex and a Claude one looks like Claude.

### Icons

Icons are resolved in this order, first match wins:

| Location | Purpose |
| --- | --- |
| `~/.config/omarchy/agent-icons/<agent>.{svg,png}` | Yours. Overrides everything. |
| `skills/omarchy-notify/icons/<agent>.{svg,png}` | Shipped with the skill. |
| `/usr/share/omarchy/shell/plugins/agents/assets/` | Omarchy's own. |

Omarchy ships marks for **claude** and **codex**. Any other agent falls back to
a robot glyph until an icon exists for it — drop `<agent>.svg` into either
writable directory to add one. The names the script recognises are `claude`,
`codex`, `opencode`, `gemini`, `copilot`, `crush`, `grok`, `pi` and `omp`.

### Using it directly

The script is useful on its own, agent or not:

```bash
skills/omarchy-notify/notify -u critical "deploy · rolled back" "Staging is green, prod reverted to 1.4.2."
```

## discord-notify

`omarchy-notify` reaches you at the desk. This one reaches you anywhere — it
posts to a Discord webhook, so a session that finishes at 2am lands on your
phone. Same bar for interrupting, same headline-and-description shape.

Each message is an embed branded with the agent's own icon, coloured by
urgency, and footed with the conversation it came from and the branch it was
on, so a wall of notifications from parallel sessions stays readable:

```
┌─────────────────────────────────────────────┐
│ 🟠 Claude                                   │
│ alcodefi · migration failed                 │
│ Rolled back at step 3. Needs a decision on  │
│ the `orders` column before I retry.         │
│ Discord notify skill · main    Today 02:14  │
└─────────────────────────────────────────────┘
```

### Setup

Installing the skill is not enough — it has nowhere to send until you give it a
webhook. This is the whole setup, done once.

**1. Create the webhook.** In Discord, right-click the channel you want the
notifications in → **Edit Channel → Integrations → Webhooks → New Webhook →
Copy Webhook URL**. A private channel in a server of your own is the usual
choice: anyone holding that URL can post to the channel, so treat it as a
secret. The name and avatar you set there do not matter, since each message
overrides both with the sending agent's.

**2. Save it where the script looks.**

```bash
mkdir -p ~/.config/discord-notify
printf '%s\n' 'https://discord.com/api/webhooks/...' > ~/.config/discord-notify/webhook
chmod 600 ~/.config/discord-notify/webhook
```

**3. Check it.**

```bash
skills/discord-notify/notify "setup · works" "First message from discord-notify."
```

Silence and exit 0 means it sent. If you have not done step 2, the script exits
1 and prints these steps rather than failing obscurely.

The file is read first from `$XDG_CONFIG_HOME` if you set it. Two overrides
take precedence over it:

| | |
| --- | --- |
| `DISCORD_WEBHOOK_URL` | Beats the file. Handy per-shell; easy to forget you set it. |
| `--webhook URL` | Beats both. For routing one project to its own channel. |

**Optional — make `critical` reach your phone.** Without a mention, every
urgency arrives at whatever volume the channel is set to, which makes the
levels decorative. Turn on **Settings → Advanced → Developer Mode**, right-click
your own name → **Copy User ID**, then add to your shell profile:

```bash
export DISCORD_NOTIFY_MENTION='<@123456789012345678>'   # or '<@&roleid>'
```

Only `critical` uses it. `normal` and `low` stay quiet.

### What it fills in for you

The agent writes the headline and description. Everything else the script works
out:

| Field | Where it comes from |
| --- | --- |
| Icon + name | The agent running it, identified by walking up the process tree |
| Colour | The `-u` urgency — red, blurple, grey |
| Footer | The conversation title, then the git branch |
| Timestamp | The send |

The conversation title is Claude Code's own: the AI-written title from the
session transcript, falling back to the derived session name, then to the
working directory's name. Other agents land on the directory name.

### Icons

Discord cannot render SVG, so an SVG icon is rasterised to PNG once with
`rsvg-convert` (or ImageMagick) and cached in `~/.cache/discord-notify/`. PNGs
are preferred where both exist. Lookup order otherwise matches `omarchy-notify`:

| Location | Purpose |
| --- | --- |
| `~/.config/omarchy/agent-icons/<agent>.{png,svg}` | Yours. Overrides everything. |
| `skills/discord-notify/icons/<agent>.{png,svg}` | Shipped with the skill. |
| `/usr/share/omarchy/shell/plugins/agents/assets/` | Omarchy's own. |

With no icon anywhere the embed simply goes out without one.

### Using it directly

```bash
skills/discord-notify/notify -u critical "deploy · rolled back" "Staging is green, prod reverted to 1.4.2."
```

Needs `curl` and `jq`.

## Repo layout

One directory per skill under `skills/`:

```
skills/
└── <skill-name>/
    └── SKILL.md      # name + description frontmatter, then the instructions
```

Adding a skill means adding its directory and a row in the table above.

## License

MIT — see [LICENSE](LICENSE).
