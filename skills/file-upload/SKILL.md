---
name: file-upload
description: Attach screenshots or a screen recording to a GitHub PR, issue or comment as evidence. Use when a change needs visual evidence (a UI change, a before/after), or the user asks to put an image or video on GitHub.
metadata:
  credits:
    idea: Theo Browne (https://github.com/t3dotgg), shown on stream
    based-on: "https://github.com/Dhruv2mars/skills/blob/main/file-upload/SKILL.md"
---

# File upload

Show the change as evidence: a before/after pair of screenshots, plus a short
recording when something moves. `gh --attach` is the only upload path: it
stores the files in GitHub's own attachment storage as it posts. It needs gh
2.99 or later and write access to the repo; without write access, post
without the media and tell the user.

## Capture

- **Before** comes from the base branch. Capture it before changing the code,
  or run the base branch from a separate `git worktree`; the working checkout
  stays on its branch.
- **Same frame:** before and after use the same page, viewport or window size,
  theme and data, so the pair lines up side by side.
- **Web page:** a headless browser screenshot at a fixed viewport, for example
  `playwright screenshot --viewport-size=1280,800 <url> after.png`. A page
  behind a login needs a saved session (`--load-storage`).
- **Desktop app or terminal:** capture that one window with the system's
  screenshot tool.
- **Video** only when the change moves or responds to input: a web flow
  recorded by a browser script, or a window recorded with the system's screen
  recorder. Convert it to MP4:
  `ffmpeg -i in.webm -vf "scale=trunc(iw/2)*2:-2" -c:v libx264 -crf 23 -pix_fmt yuv420p demo.mp4`.
  Size limits: images and GIFs 10 MB; videos 10 MB on GitHub Free, 100 MB on
  paid plans. Raise `-crf` to shrink a video, at the cost of sharp text.
- **Only the app on screen**, with no other tabs or windows, secrets, tokens,
  `.env` values or personal data. Uploads cannot be deleted, so check every
  frame before posting. Media from a private repo stays in that repo: post it
  only where the same people can see it.

## Write and post

Put `body.md` and the media in one temporary folder and run `gh` from there.
Each `./` reference whose file is passed with `--attach` is swapped for its
GitHub URL.

```markdown
| Before | After |
| --- | --- |
| ![Settings page before](./before.png) | ![Settings page after](./after.png) |

![Demo](./demo.mp4)
```

```bash
gh pr create --body-file body.md --attach ./before.png --attach ./after.png --attach ./demo.mp4
gh pr comment <n> --body-file body.md --attach ./before.png --attach ./after.png
```

- A video renders as a player only as `![...](./demo.mp4)` alone in its own
  paragraph. In a table or a sentence it becomes a plain link.
- `gh pr edit --attach` with no body flag appends to the current body. To
  place media inside the existing body, start `body.md` from
  `gh pr view <n> --json body -q .body`, because `--body-file` replaces the
  whole body. The `gh issue` commands take `--attach` the same way.
- If some uploads fail, gh posts the rest and exits non-zero: retry only the
  failed files.

## Check

The posted body has no `./` paths left, and each video URL sits alone on its
own line. Then fetch the rendered HTML (`gh api <comment, issue or PR API URL>
-H 'Accept: application/vnd.github.html+json' --jq .body_html`) and confirm one
`<img>` per image and one `<video>` per video.
