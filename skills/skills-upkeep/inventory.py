#!/usr/bin/env python3
"""List the agent skills on this machine and where each comes from.

usage: inventory.py [ROOT ...]        (default roots: ~/Work ~/Projects ~/Documents)

Prints three sections:
  global   ~/.agents/skills (what ~/.claude/skills links to): each skill's source
           from the `npx skills` lock, or who owns it (a symlink to an app or repo,
           or "unmanaged"), model- or user-invoked, and its description length;
  plugins  Claude Code plugins enabled in ~/.claude/settings.json;
  projects every .claude/skills and .agents/skills folder under ROOTs, with its
           repo, whether the skills are committed, and the skills-lock.json version.
Read-only.
"""
import glob, json, os, re, subprocess, sys

HOME = os.path.expanduser("~")
GLOBAL = os.path.join(HOME, ".agents/skills")
LOCK = os.path.join(HOME, ".local/state/skills/.skill-lock.json")


def frontmatter(path):
    try:
        text = open(path, errors="ignore").read()
    except OSError:
        return {}
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = m.group(1)
    desc = re.search(r"^description:\s*(.*?)(?=^\S[\w-]*:|\Z)", fm, re.S | re.M)
    return {
        "user": bool(re.search(r"^disable-model-invocation:\s*true", fm, re.M)),
        "desc": len(re.sub(r"\s+", " ", desc.group(1)).strip(" >|-\"'")) if desc else 0,
    }


def section_global():
    lock = json.load(open(LOCK))["skills"] if os.path.exists(LOCK) else {}
    print("## global (~/.agents/skills)\n")
    print("| skill | source | invocation | description chars |\n|---|---|---|---|")
    for name in sorted(os.listdir(GLOBAL)):
        p = os.path.join(GLOBAL, name)
        if name.startswith(".") or name == "synced":
            continue
        if name in lock:
            src = lock[name]["source"]
        elif os.path.islink(p):
            src = "link → " + os.path.dirname(os.readlink(p))
        else:
            src = "unmanaged (no lock entry)"
        fm = frontmatter(os.path.join(p, "SKILL.md"))
        print(f"| {name} | {src} | {'user' if fm.get('user') else 'model'} | {fm.get('desc', '?')} |")
    stale = [n for n in lock if not os.path.exists(os.path.join(GLOBAL, n))]
    if stale:
        print(f"\nIn the lock but missing on disk (an `update` would reinstall them): {', '.join(stale)}")
    synced = glob.glob(os.path.join(GLOBAL, "synced/*/manifest.json"))
    for m in synced:
        try:
            names = [s.get("name") for s in json.load(open(m)).get("skills", [])]
            print(f"\nclaude.ai synced skills (managed on claude.ai): {', '.join(names)}")
        except Exception:
            pass


def section_plugins():
    s = os.path.join(HOME, ".claude/settings.json")
    plugins = json.load(open(s)).get("enabledPlugins", {}) if os.path.exists(s) else {}
    on = [k for k, v in plugins.items() if v is True]
    print(f"\n## plugins enabled in ~/.claude/settings.json\n\n{', '.join(on) or 'none'}")


def git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True).stdout.strip()


def section_projects(roots):
    print("\n## projects\n\n| folder | repo | skills | committed | lock |\n|---|---|---|---|---|")
    seen = set()
    for root in roots:
        for d in glob.glob(os.path.join(root, "**/.claude/skills"), recursive=True) + \
                 glob.glob(os.path.join(root, "**/.agents/skills"), recursive=True):
            if "/node_modules/" in d or "/.repos/" in d or os.path.realpath(d) == os.path.realpath(GLOBAL) or d in seen:
                continue
            seen.add(d)
            names = sorted(n for n in os.listdir(d) if not n.startswith("."))
            if not names:
                continue
            top = git(d, "rev-parse", "--show-toplevel")
            url = re.sub(r".*github.com[:/]", "", git(d, "remote", "get-url", "origin")).removesuffix(".git") if top else "-"
            tracked = git(top, "ls-files", os.path.relpath(d, top)) if top else ""
            lockf = os.path.join(top or os.path.dirname(os.path.dirname(d)), "skills-lock.json")
            ver = json.load(open(lockf)).get("version", "?") if os.path.exists(lockf) else "-"
            short = d.replace(HOME, "~")
            print(f"| {short} | {url or 'no remote'} | {len(names)}: {' '.join(names)[:120]} | "
                  f"{'yes' if tracked else 'no'} | {ver} |")


if __name__ == "__main__":
    roots = [os.path.expanduser(r) for r in (sys.argv[1:] or ["~/Work", "~/Projects", "~/Documents"])]
    section_global()
    section_plugins()
    section_projects(roots)
