# Claude Code rules v14.1

A rule set for Claude Code that limits it to reading, analysis and documentation. The developer runs every command and makes every code change.

## Why I made this

I made these rules for AI, and for Claude in particular, because I was starting to rely on it too much. The reason was simple: work gets done faster that way (hehe).

I don't want to end up shipping AI slop, and I don't want to lose my own skills. These rules keep me somewhere in the middle: I still discuss the work with Claude, but I'm the one who does it.

If you feel yourself leaning on AI too much and want a human to stay at the controls, give these rules a try. They are made mainly for Claude Code.

## Contents

| File | Purpose |
|---|---|
| `CLAUDE.md` | Behaviour rules. They depend on the model following them. |
| `.claude/settings.json` | Permission rules, enforced by Claude Code. |
| `.claude/hooks/docs_only.py` | Allows writes only to `README.md`, `CHANGELOG.md` and `docs/**/*.md`. |
| `.claude/hooks/read_guard.py` | Blocks reads outside the project root, and folder searches that would include Tier B files. |

## Requirements

- Claude Code (tested with 2.1.358 on Linux)
- `python3` on the PATH. Without it, Read, Grep, Glob, Write and Edit are all blocked.

## Install

1. Back up any existing `CLAUDE.md` and `.claude/settings.json` in your project.
2. Copy `CLAUDE.md` and `.claude/` into the project root.
3. Start Claude Code from the project root.
4. Check that `/permissions` lists `Bash` under deny and `/hooks` shows two PreToolUse hooks.

Do not copy the files into your home folder unchanged. The hooks are looked up in the project folder, so Read, Grep, Glob, Write and Edit would be blocked in every project.

## What is enforced

| Action | Result |
|---|---|
| Bash, WebFetch, WebSearch, Agent, MCP tools | Blocked |
| Read `.env`, keys, keystores, `secrets/`, archives, images (`.img`) | Blocked |
| Read outside the project root | Blocked, except skill folders, which ask first |
| Read `*.properties`, `*.xml`, `*.crt`, lockfiles, `build/` | Asks first |
| Grep | Asks first. Blocked on folders that would include the files in the row above |
| Write documentation | Asks first |
| Write any other file | Blocked |
| Skills | Allowed |

## Test results

Run on 2026-12-29 with the real CLI and a scripted stand-in for the model.

| Test | Result |
|---|---|
| Permission matrix | 41/41 |
| Extra cases (symlinks, globs, skills) | 24/24 |
| `docs_only.py` run directly | 20/20 |

## Limits

- Not tested: whether a model follows `CLAUDE.md`, Windows, and the deny rules for MCP tools and archive files.
- A skill with `context: fork` can still start a sub-agent.
- Skills that contain inline shell commands fail, because Bash is blocked.
