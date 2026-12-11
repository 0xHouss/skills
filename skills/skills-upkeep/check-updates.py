#!/usr/bin/env python3
"""Check installed skills against their upstream GitHub folders, file by file.

usage: check-updates.py global
       check-updates.py REPO_DIR            (a repo with skills-lock.json)

For each skill with a recorded source, compares every local file's git blob hash
with the same path upstream (default branch), ignoring file modes, and reports
up to date, or which files changed, appeared or disappeared upstream. A skill
whose upstream folder is gone is reported as removed upstream. When the skill
sits at the repo root (skillPath "SKILL.md"), only the files installed locally
are compared, since the repo root also holds files that are never installed.
Read-only: GitHub API through `gh`.
"""
import json, os, subprocess, sys

trees = {}
# Upstream files `npx skills add` doesn't install, so their absence locally is normal.
NOT_INSTALLED = {"metadata.json"}


def upstream_files(source):
    """{path: blob sha} for the source repo's default branch."""
    if source not in trees:
        r = subprocess.run(["gh", "api", f"repos/{source}/git/trees/HEAD?recursive=1"],
                           capture_output=True, text=True, timeout=120)
        tree = json.loads(r.stdout).get("tree", []) if r.returncode == 0 else []
        trees[source] = {e["path"]: e["sha"] for e in tree if e["type"] == "blob"}
    return trees[source]


def local_files(folder):
    out = {}
    for d, dirs, files in os.walk(folder):
        dirs[:] = [x for x in dirs if x not in (".git", "node_modules", "__pycache__")]
        for f in files:
            p = os.path.join(d, f)
            if os.path.islink(p):
                continue
            sha = subprocess.run(["git", "hash-object", p], capture_output=True, text=True).stdout.strip()
            out[os.path.relpath(p, folder)] = sha
    return out


def check(name, source, skill_path, folder):
    up_all = upstream_files(source)
    if not up_all:
        return f"? {name}: cannot read {source}"
    base = os.path.dirname(skill_path)
    prefix = base + "/" if base else ""
    up = {p[len(prefix):]: s for p, s in up_all.items() if p.startswith(prefix)}
    loc = local_files(folder)
    if base and not up:
        return f"REMOVED upstream  {name}  ({source}: {base} is gone)"
    if not base:  # root skill: compare installed files only
        up = {p: s for p, s in up.items() if p in loc}
    changed = sorted(p for p in loc if p in up and up[p] != loc[p])
    gone = sorted(p for p in loc if p not in up)
    new = sorted(p for p in up if p not in loc and os.path.basename(p) not in NOT_INSTALLED)
    if not (changed or gone or new):
        return f"up to date        {name}"
    parts = []
    if changed:
        parts.append(f"{len(changed)} changed")
    if new:
        parts.append(f"{len(new)} new upstream")
    if gone:
        parts.append(f"{len(gone)} removed upstream")
    return f"UPDATE AVAILABLE  {name}  ({', '.join(parts)}: {', '.join((changed + new + gone)[:4])})"


def main():
    if sys.argv[1:] == ["global"]:
        lock = json.load(open(os.path.expanduser("~/.local/state/skills/.skill-lock.json")))["skills"]
        rows = [(n, s["source"], s["skillPath"], os.path.expanduser(f"~/.agents/skills/{n}")) for n, s in lock.items()]
    else:
        repo = os.path.abspath(sys.argv[1])
        lock = json.load(open(os.path.join(repo, "skills-lock.json")))["skills"]
        rows = []
        for n, s in lock.items():
            folder = next((os.path.realpath(p) for p in (os.path.join(repo, ".claude/skills", n),
                                                         os.path.join(repo, ".agents/skills", n)) if os.path.isdir(p)), None)
            rows.append((n, s["source"], s["skillPath"], folder))
    for n, source, path, folder in sorted(rows):
        if not folder or not os.path.isdir(folder):
            print(f"not on disk       {n}  (in the lock only)")
            continue
        print(check(n, source, path, folder))


if __name__ == "__main__":
    main()
