#!/usr/bin/env python3
"""A SessionStart hook: put the wiki within reach of the agent.

This repository holds only what nothing outside this project would cite. Each
fact about the world is in a wiki, a different repository. `wiki.json` names
it. This hook gets the wiki into a cache directory, with the GitHub login of
the machine, and tells the agent where it is. The agent then reads it with
its file tools.

The cache is not state. Delete it, and the next session makes it again. No
person and no agent writes in it.

The hook never stops a session. When it cannot get the wiki, it says so, and
it names the way to read one file with `gh`.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

MAX_INDEX = 6000


def message():
    cfg = common.config()
    if not cfg["repo"]:
        return ("This project is not connected to a wiki. Facts about the world have no home here. Tell the user, "
                "and offer to run: `python3 .claude/wiki/connect.py OWNER/REPO --page projects/SLUG.md`.")
    try:
        cache, error = common.fetch(cfg)
    except (OSError, subprocess.TimeoutExpired) as problem:
        cache, error = common.cache_dir(cfg), f"{type(problem).__name__}: {problem}"
    root = os.path.join(cache, cfg["subdir"])
    index = os.path.join(root, "index.md")
    if not os.path.isfile(index):
        path = "/".join(part for part in (cfg["subdir"], "index.md") if part)
        return (f"The wiki `{cfg['repo']}` is not available in this session ({error or 'no index.md'}). Facts about "
                f"the world are there, not in this repository. To read one file: `gh api repos/{cfg['repo']}/contents/"
                f"{path} -H 'Accept: application/vnd.github.raw'`. Start at that index.")
    when = common.run("git", "-C", cache, "log", "-1", "--format=%cI").stdout.strip()
    lines = [
        f"The wiki `{cfg['repo']}` is at `{root}`, as of its commit of {when}"
        + (f" (the fetch of this session failed: {error}; this is an older copy)." if error else "."),
        "Each fact about the world, about the owner and about the inquiry is there. This repository holds only what "
        "nothing outside this project would cite. Do not copy a page of the wiki into this repository.",
        "Read it with your file tools: open `index.md`, then the `index.md` of a kind, then the page. Search with "
        "grep. The frontmatter key `x-wiki-linked-from` of a page has its reverse links, as paths from the bundle root. The `okf-consume` skill, if it "
        "is installed, reports the trust and the freshness of each page that you use.",
        "Never write in that directory. To send the wiki a fact that you learned here, run "
        "`python3 .claude/wiki/capture.py SLUG < file`. It opens a pull request that adds the file to the inbox of "
        "the wiki.",
    ]
    if cfg.get("page"):
        lines.append(f"The page of this project is `{os.path.join(root, cfg['page'])}`. Read it first.")
    text = open(index, encoding="utf-8").read()
    if len(text) <= MAX_INDEX:
        lines.append("The root index of the wiki:\n\n" + text)
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        json.load(sys.stdin)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": message()}}))
    except Exception as error:  # a fault of this hook must not stop a session
        print(f"wiki fetch: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
