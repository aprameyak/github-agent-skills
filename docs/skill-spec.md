# Skill specification

Canonical skills live in `skills/<name>/SKILL.md` and follow the open Agent Skills convention:

```markdown
---
name: skill-name
description: What it does and when to use it
---

# Instructions
```

## Contract

Every skill should declare (in docs or the skill body):

| Field | Description |
| --- | --- |
| `name` | Lowercase hyphenated id |
| `description` | Trigger phrases + purpose |
| `required capabilities` | e.g. `auth`, `snapshot`, `analyze`, `recap` |
| `read/write` | `read_only` or mutation policy |
| `risk level` | max risk the skill may initiate |
| `evidence requirements` | findings must cite snapshot evidence |
| `failure behavior` | explain permission/partial failures honestly |

## Primary skills (v0.1)

- `github-checkup`
- `github-cleanup`
- `github-polish`
- `github-fix`
- `github-today`
- `github-recap`

## Agent install locations

| Agent | Skills directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` |
| OpenAI Codex CLI | `~/.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` |

`./install.sh` can symlink or copy into these locations.

## GitHub CLI prerequisites

Skills read GitHub through the local `gh` login. Check that before a snapshot:

```bash
gh auth status
github-agent auth-check
github-agent auth-check --json
```

`auth-check` exits 0 when `gh` is logged in and 1 otherwise. A snapshot should wait until that check succeeds.

If `gh` is missing, install it from https://cli.github.com/ and run `gh auth login`.

If `gh` is installed but logged out, `gh auth status` prints that no account is logged in. Run `gh auth login` and check again.

If the token is expired or revoked, `gh auth status` fails and `github-agent auth-check` exits 1. Run `gh auth login` to replace the session, then retry the snapshot.

If the login is for the wrong account, `gh auth status` shows the current user. Switch with `gh auth login` before collecting a snapshot.
