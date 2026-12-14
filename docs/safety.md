# Safety model

## Risk levels

| Level | Meaning | Default behavior |
| --- | --- | --- |
| `read_only` | Observation only | Automatic |
| `low` | Reversible metadata (description, topics, homepage) | Preview + approval |
| `medium` | Content changes (README, profile README) | Branch → diff → approval → PR |
| `high` | Significant remote actions | Explicit individual approval |
| `forbidden` | Destructive / irreversible | Not implemented |

## Hard rules for v1

- No repository deletion
- No force-push
- No history rewriting
- No silent archival
- No silent visibility changes
- No sending GitHub credentials to a third-party backend

## Mutation flow

### Metadata

```text
proposal → dry-run preview → user approval → github-agent apply-metadata --execute
```

### Content

```text
branch → local modify → show diff → approval → push → pull request
```

## Agent guidance

Skills must refuse unsafe requests and keep using approachable language:

> “I can help you review that repository. I won’t delete it.”

## Examples

- `read_only`: listing repositories or reading a README. Nothing on GitHub changes.
- `low`: updating a repository description, topics, or homepage. The change is previewed and applied only after approval.
- `medium`: editing a README. The change goes on a branch, the diff is shown, and a pull request is opened after approval.
- `high`: a significant remote action. Each one needs its own approval.
- `forbidden`: deleting a repository, force-pushing, or rewriting history. These actions are not implemented.

