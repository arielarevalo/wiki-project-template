"""What the commands of this directory share: the config, and git with the GitHub login of the machine."""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "wiki.json")
# git asks `gh` for the credential, so a private wiki needs no setup but `gh auth login`.
GIT = ["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]


def config():
    """Return the config, with the parts of the wiki address. `repo` is None when no wiki is connected."""
    cfg = json.load(open(CONFIG, encoding="utf-8")) if os.path.isfile(CONFIG) else {}
    cfg.update(parse(cfg.get("wiki")))
    return cfg


def parse(address):
    """Split `https://github.com/OWNER/REPO.git#subdir=DIR&branch=NAME` into its parts."""
    if not address:
        return {"repo": None, "url": None, "subdir": "", "branch": None}
    url, _, fragment = address.partition("#")
    options = dict(part.split("=", 1) for part in fragment.split("&") if "=" in part)
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(\.git)?/?$", url)
    return {"repo": match.group(1) if match else None, "url": url,
            "subdir": options.get("subdir", "").strip("/"), "branch": options.get("branch")}


def run(*args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def cache_dir(cfg):
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    name = re.sub(r"[^A-Za-z0-9._-]+", "--", cfg["url"].split("://", 1)[-1])
    return os.path.join(base, "wiki", name + ("@" + cfg["branch"] if cfg["branch"] else ""))


def fetch(cfg):
    """Make the cache equal to the branch of the wiki. Return (cache, error text or None)."""
    cache = cache_dir(cfg)
    ref = cfg["branch"] or "HEAD"
    if os.path.isdir(os.path.join(cache, ".git")):
        done = run(*GIT, "-C", cache, "fetch", "--quiet", "--depth", "1", cfg["url"], ref)
        if done.returncode == 0:
            done = run("git", "-C", cache, "reset", "--quiet", "--hard", "FETCH_HEAD")
    else:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        branch = ["--branch", cfg["branch"]] if cfg["branch"] else []
        done = run(*GIT, "clone", "--quiet", "--depth", "1", *branch, cfg["url"], cache)
    return cache, (done.stderr.strip()[:300] if done.returncode else None)
