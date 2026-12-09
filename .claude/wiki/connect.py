#!/usr/bin/env python3
"""Connect this project to a wiki, or to a different wiki.

  python3 .claude/wiki/connect.py OWNER/REPO [--subdir context] [--branch NAME] [--page projects/SLUG.md]
  python3 .claude/wiki/connect.py --show

OWNER/REPO   the GitHub repository of the wiki. A full git URL also works
--subdir     the directory of the OKF bundle in that repository. Default: context
--branch     the branch to read. Default: the default branch of the wiki
--page       the page of this project in the wiki, below the bundle root

The command gets the wiki one time to test the connection, and then writes
`.claude/wiki/wiki.json`. That file is the whole connection:

  { "wiki": "https://github.com/OWNER/REPO.git#subdir=context", "page": "projects/SLUG.md" }

To use a different wiki, run the command again, or change the file. Commit
the file, so that each clone of this project reads the same wiki.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def main(argv):
    if argv == ["--show"]:
        cfg = common.config()
        print(json.dumps({key: cfg.get(key) for key in ("wiki", "page", "repo", "subdir", "branch")}, indent=2))
        return 0
    opts, rest, i = {}, [], 0
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]
            i += 1
        else:
            rest.append(argv[i])
        i += 1
    if len(rest) != 1:
        print(__doc__)
        return 2
    url = rest[0] if "://" in rest[0] or rest[0].startswith("git@") else f"https://github.com/{rest[0]}.git"
    fragment = [f"subdir={opts.get('subdir', 'context')}"] + ([f"branch={opts['branch']}"] if "branch" in opts else [])
    address = url + "#" + "&".join(fragment)
    cfg = {"wiki": address, "page": opts.get("page"), **common.parse(address)}
    if not cfg["repo"]:
        raise SystemExit("connect.py: the wiki must be a GitHub repository")
    cache, error = common.fetch(cfg)
    if error:
        raise SystemExit(f"connect.py: cannot get {cfg['repo']}: {error}\nSign in with `gh auth login`, and test the name.")
    root = os.path.join(cache, cfg["subdir"])
    index = os.path.join(root, "index.md")
    if not os.path.isfile(index) or "okf_version" not in open(index, encoding="utf-8").read(600):
        raise SystemExit(f"connect.py: {cfg['repo']} has no OKF bundle at `{cfg['subdir'] or '.'}`: "
                         f"no index.md with okf_version. Give the directory with --subdir.")
    if cfg["page"] and not os.path.isfile(os.path.join(root, cfg["page"])):
        raise SystemExit(f"connect.py: the wiki has no page `{cfg['page']}`. Make the page in the wiki first, "
                         f"or connect with no --page and add it later.")
    with open(common.CONFIG, "w", encoding="utf-8") as handle:
        json.dump({"wiki": address, "page": cfg["page"]}, handle, indent=2)
        handle.write("\n")
    print(f"Connected to {cfg['repo']}, bundle `{cfg['subdir'] or '.'}`"
          + (f", page `{cfg['page']}`" if cfg["page"] else ", no page of this project yet") + ". Commit .claude/wiki/wiki.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
