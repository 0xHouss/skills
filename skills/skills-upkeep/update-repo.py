#!/usr/bin/env python3
"""Update a repo's committed skills to upstream without rewriting its skills-lock.json.

usage: update-repo.py REPO_DIR [SKILL ...]     (no SKILL: every skill in the repo's lock)

Running `npx skills add` inside a repo whose skills-lock.json is an older version
rewrites the whole file and blanks the other entries' hashes. So this installs
fresh copies into a scratch project instead, one `npx skills add` per source, then:
  - replaces each skill's folder in the repo's .claude/skills and .agents/skills
    (real folders only; a symlink to the other folder is left alone);
  - updates that skill's computedHash and skillPath in the repo's lock, keeping the
    file's version, key order and every other entry.
It doesn't commit. Review `git diff --stat` (a big deletion usually means upstream
dropped files: confirm against upstream before committing).
"""
import collections, json, os, shutil, subprocess, sys, tempfile

repo = os.path.abspath(sys.argv[1])
lock_path = os.path.join(repo, "skills-lock.json")
lock = json.load(open(lock_path))
wanted = sys.argv[2:] or list(lock["skills"])
by_source = collections.defaultdict(list)
for n in wanted:
    if n not in lock["skills"]:
        sys.exit(f"{n} is not in {lock_path}")
    by_source[lock["skills"][n]["source"]].append(n)

scratch = tempfile.mkdtemp(prefix="skills-upkeep-")
try:
    subprocess.run(["git", "init", "-q", scratch], check=True)
    for source, names in by_source.items():
        args = ["npx", "--yes", "skills@latest", "add", source, "-a", "claude-code", "-y"]
        for n in names:
            args += ["-s", n]
        r = subprocess.run(args, cwd=scratch, capture_output=True, text=True, timeout=600)
        if r.returncode:
            sys.exit(f"npx skills add {source} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
    fresh = json.load(open(os.path.join(scratch, "skills-lock.json")))["skills"]
    changed = []
    for n in wanted:
        if n not in fresh:
            print(f"{n}: not installed from upstream (renamed or removed there?), left as is")
            continue
        src = os.path.join(scratch, ".claude/skills", n)
        for d in (".claude/skills", ".agents/skills"):
            dst = os.path.join(repo, d, n)
            if os.path.isdir(dst) and not os.path.islink(dst):
                shutil.rmtree(dst)
                shutil.copytree(src, dst, symlinks=True)
        e = lock["skills"][n]
        if e.get("computedHash") != fresh[n]["computedHash"] or e.get("skillPath") != fresh[n]["skillPath"]:
            e["computedHash"], e["skillPath"] = fresh[n]["computedHash"], fresh[n]["skillPath"]
            changed.append(n)
    with open(lock_path, "w") as fh:
        fh.write(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")
    print(f"updated {len(changed)} of {len(wanted)}: {', '.join(changed) or 'none'}")
finally:
    shutil.rmtree(scratch, ignore_errors=True)
