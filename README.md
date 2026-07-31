# GitHub Actions Linter Bot

A reusable GitHub Action that runs `flake8` (Python) and `eslint` (JS/TS) against a repo and posts (or updates) a single summary comment on the pull request.

## What's inside
- `action.yml` — the composite action definition (inputs, steps)
- `src/lint.py` — runs flake8/eslint and writes plain-text reports
- `src/comment.py` — posts/updates a PR comment with both reports via the GitHub REST API
- `.github/workflows/example-usage.yml` — example workflow showing how another repo would consume this action

## Usage (from a consuming repo)
```yaml
- uses: javeriadevops/github-actions-linter-bot@v1
  with:
    github-token: ${{ secrets.GITHUB_TOKEN }}
    python-path: "."
    js-path: "src"
```
Give the workflow `pull-requests: write` permission so it can post comments.

## How it works
1. Runs flake8 over `python-path`, eslint over `js-path`.
2. Writes both results to text reports.
3. On `pull_request` events, posts a single comment (updates it in place on re-runs, using an HTML marker to find its own previous comment).

## Tech
GitHub Actions (composite action), Python, flake8, eslint, GitHub REST API
