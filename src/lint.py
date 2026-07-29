#!/usr/bin/env python3
"""
lint.py - Runs flake8 or eslint over a path and writes a plain-text report.

Used internally by action.yml. Never fails the step on lint errors directly;
the caller decides what to do with the report (this keeps the PR-comment
step able to run even when lint errors are found).
"""
import argparse
import shutil
import subprocess
import sys


def run_flake8(path: str, args: str, output: str):
    cmd = ["flake8", path] + args.split()
    result = subprocess.run(cmd, capture_output=True, text=True)
    report = result.stdout + result.stderr
    with open(output, "w") as f:
        f.write(report if report.strip() else "No flake8 issues found.")
    print(report)


def run_eslint(path: str, output: str):
    if not shutil.which("npx"):
        with open(output, "w") as f:
            f.write("npx not available, skipped eslint.")
        return

    # Skip gracefully if there's no eslint config in the repo
    cmd = ["npx", "--yes", "eslint", path, "--no-error-on-unmatched-pattern"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        report = result.stdout + result.stderr
    except Exception as exc:  # noqa: BLE001 - report any failure, don't crash the job
        report = f"eslint could not run: {exc}"

    with open(output, "w") as f:
        f.write(report if report.strip() else "No eslint issues found.")
    print(report)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", required=True, choices=["flake8", "eslint"])
    parser.add_argument("--path", required=True)
    parser.add_argument("--args", default="")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.tool == "flake8":
        run_flake8(args.path, args.args, args.output)
    else:
        run_eslint(args.path, args.output)


if __name__ == "__main__":
    sys.exit(main())
