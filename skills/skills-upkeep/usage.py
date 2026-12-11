#!/usr/bin/env python3
"""Count how often each skill was used, from Claude Code transcripts.

usage: usage.py [TRANSCRIPT_DIR ...]   (default: ~/.claude/projects)

A use is a Skill tool call, a /slash command, or a tool call that reads a
skill's SKILL.md directly (how area skills get used from outside their folder).
Prints one row per skill: invocations, SKILL.md reads, sessions, last date, and
the date range the transcripts cover (Claude Code deletes transcripts older than
`cleanupPeriodDays`, 30 by default, so older use is invisible).
"""
import collections, glob, json, os, re, sys

CMD = re.compile(r"<command-name>/?([A-Za-z0-9:_.-]+)</command-name>")
READ = re.compile(r"([A-Za-z0-9_.-]+)/SKILL\.md")
roots = [os.path.expanduser(r) for r in (sys.argv[1:] or ["~/.claude/projects"])]

calls, reads = collections.Counter(), collections.Counter()
sessions, last = collections.defaultdict(set), {}
first_seen, last_seen = "9999", ""
for root in roots:
    for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        try:
            fh = open(f, errors="ignore")
        except OSError:
            continue
        for line in fh:
            if "Skill" not in line and "command-name" not in line and "SKILL.md" not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = (d.get("timestamp") or "")[:10]
            if ts:
                first_seen, last_seen = min(first_seen, ts), max(last_seen, ts)
            c = (d.get("message") or {}).get("content")
            found = []
            if isinstance(c, str) and d.get("type") == "user":
                found += [("call", s) for s in CMD.findall(c)]
            for x in c if isinstance(c, list) else []:
                if not isinstance(x, dict):
                    continue
                if x.get("type") == "tool_use":
                    inp = x.get("input") or {}
                    if str(x.get("name", "")).endswith("Skill") and inp.get("skill"):
                        found.append(("call", inp["skill"]))
                    else:
                        found += [("read", s) for s in set(READ.findall(json.dumps(inp)))]
                elif x.get("type") == "text" and d.get("type") == "user":
                    found += [("call", s) for s in CMD.findall(x.get("text", ""))]
            for kind, s in found:
                (calls if kind == "call" else reads)[s] += 1
                sessions[s].add(f)
                last[s] = max(last.get(s, ""), ts)

print(f"transcripts cover {first_seen} → {last_seen}\n")
print("| skill | invocations | SKILL.md reads | sessions | last used |\n|---|---|---|---|---|")
for s in sorted(sessions, key=lambda s: (-(calls[s] + reads[s]), s)):
    print(f"| {s} | {calls[s]} | {reads[s]} | {len(sessions[s])} | {last[s]} |")
print("\nNot listed = not used in that window. Built-in commands (/model, /mcp) appear too; ignore them.")
