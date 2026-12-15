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

## `github-checkup` Skill Specification

`github-checkup` provides a read-only overview of a GitHub account across profile presentation, repository clarity, cleanup candidates, and active attention items without mutating anything on GitHub.

### Contract Summary

| Field | Value |
| --- | --- |
| `name` | `github-checkup` |
| `description` | Read-only GitHub account checkup summarizing profile health, repository presentation, cleanup hints, and active attention items |
| `required capabilities` | `auth` (`github-agent auth-check --json`), `snapshot` (`AccountSnapshot` via live `gh` or `--snapshot`), `analyze` (`--skill github-checkup`) |
| `read/write` | `read_only` (never modifies repositories, issues, PRs, or profile state) |
| `risk level` | `read_only` for execution (individual findings report suggested next-step risk levels from `read_only` to `medium`) |
| `evidence requirements` | Every finding attaches structured `evidence` keys from the `AccountSnapshot`; heuristic checks are marked `heuristic: true` (`[heuristic]`) |
| `failure behavior` | Fails fast if `gh` authentication is invalid; reports partial snapshot collection via `meta.warning_count` rather than inventing data |

### Inputs & Invocation

1. **Verify `gh` login**:
   ```bash
   github-agent auth-check --json
   ```
2. **Collect and run checkup against live `gh` data**:
   ```bash
   github-agent checkup
   github-agent checkup --json
   ```
3. **Or reuse a saved `AccountSnapshot` offline** (conforming to `schemas/account_snapshot.schema.json`, e.g., `tests/fixtures/new_user.json`):
   ```bash
   github-agent snapshot --out /tmp/gh-snapshot.json
   github-agent checkup --snapshot /tmp/gh-snapshot.json
   ```

Internally, `--skill github-checkup` combines four deterministic analyzers from `github_agent/analyzers/__init__.py`:
- `analyze_profile`: missing `name`, `bio`, `website`, or profile README (`<login>/<login>`).
- `analyze_presentation`: missing repository README, description, or topics.
- `analyze_cleanup`: sparse or stale repositories (`[heuristic]`).
- `analyze_attention`: open review requests, failed workflows, or waiting items.

Findings are deduplicated, sorted by priority, and limited in human output so small accounts receive concise feedback and larger accounts see prioritized highlights.

### Sample Text Output (`tests/fixtures/new_user.json`)

```console
$ github-agent checkup --snapshot tests/fixtures/new_user.json
GitHub Checkup

I looked through your profile and 3 repositories.

I found 8 things worth looking at:

- 5 quick fixes
- 1 project that could be easier to understand

Most useful findings:

• “hello-world” is missing a README (hello-world)
  Without a README, visitors have to guess what the project does and how to get started.
  Evidence: has_readme=False, size=2
  Suggested next step: add readme
  Risk: medium · confidence: high

• [heuristic] Consider reviewing sparse repository “hello-world” (hello-world)
  This repository looks nearly empty and has no README. It may be an abandoned experiment — or a project you still plan to finish.
  Evidence: size=2, has_readme=False
  Suggested next step: review sparse repo
  Risk: read_only · confidence: medium
```

### Sample JSON Output (`--json`)

When `--json` is passed (or via `github-agent findings --snapshot tests/fixtures/new_user.json --skill github-checkup`), output follows `schemas/findings.schema.json`:

```json
{
  "generated_at": "2026-12-15T06:16:02Z",
  "viewer_login": "newbie",
  "skill": "github-checkup",
  "findings": [
    {
      "id": "missing-readme:hello-world",
      "category": "documentation",
      "severity": "attention",
      "confidence": "high",
      "title": "“hello-world” is missing a README",
      "explanation": "Without a README, visitors have to guess what the project does and how to get started.",
      "evidence": {
        "has_readme": false,
        "size": 2
      },
      "recommended_action": "add_readme",
      "risk": "medium",
      "repository": "hello-world",
      "heuristic": false,
      "tags": ["readme"]
    }
  ]
}
```
