#!/usr/bin/env python3
"""
comment.py - Posts (or updates) a single PR comment summarizing lint results.

Reads GITHUB_TOKEN and GITHUB_EVENT_PATH / GITHUB_REPOSITORY from the
environment, which GitHub Actions provides automatically.
"""
import argparse
import json
import os
import urllib.request


MARKER = "<!-- linter-bot-report -->"


def read_report(path: str) -> str:
    if not os.path.exists(path):
        return "(no report generated)"
    with open(path) as f:
        content = f.read().strip()
    return content or "No issues found."


def build_body(flake8_report: str, eslint_report: str) -> str:
    return (
        f"{MARKER}\n"
        "### 🤖 Linter Bot Report\n\n"
        "**flake8**\n```\n" + flake8_report[:3000] + "\n```\n\n"
        "**eslint**\n```\n" + eslint_report[:3000] + "\n```\n"
    )


def github_api_request(url: str, token: str, method: str = "GET", data=None):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--flake8-report", required=True)
    parser.add_argument("--eslint-report", required=True)
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    event_path = os.environ.get("GITHUB_EVENT_PATH")

    if not (token and repo and event_path):
        print("Missing GitHub Actions environment, skipping comment post.")
        return

    with open(event_path) as f:
        event = json.load(f)
    pr_number = event.get("pull_request", {}).get("number")
    if not pr_number:
        print("Not a pull_request event, skipping comment post.")
        return

    body = build_body(
        read_report(args.flake8_report),
        read_report(args.eslint_report),
    )

    comments_url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    existing = github_api_request(comments_url, token)
    bot_comment = next((c for c in existing if MARKER in c.get("body", "")), None)

    if bot_comment:
        update_url = f"https://api.github.com/repos/{repo}/issues/comments/{bot_comment['id']}"
        github_api_request(update_url, token, method="PATCH", data={"body": body})
        print("Updated existing linter comment.")
    else:
        github_api_request(comments_url, token, method="POST", data={"body": body})
        print("Posted new linter comment.")


if __name__ == "__main__":
    main()
