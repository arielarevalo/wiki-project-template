# Wiki project template

A template for the repository of one project of a person who has a wiki.

The wiki is the one place for what the person knows, wants and decides. A project repository does not copy it. This template gives a project three things:

- **Read.** At the start of each session, a hook gets the wiki into a cache, with the GitHub login of the machine, and tells the agent where it is. The agent reads it with its file tools.
- **Write.** `python3 .claude/wiki/capture.py SLUG < file` sends the wiki one file for its inbox, as a pull request.
- **A contract.** [`AGENTS.md`](AGENTS.md) says what goes in the wiki and what stays here.

Nothing is configured with a local path, and the cache is not state. A clone of the project works on any machine that is signed in to GitHub.

## Start a project

1. Make a repository from this template.
2. Sign in to GitHub on the machine: `gh auth login`.
3. Connect the project to the wiki:

   ```bash
   python3 .claude/wiki/connect.py OWNER/REPO --page projects/SLUG.md
   ```

   `--page` is the page of this project in the wiki. Make the page in the wiki first, or leave the option out and connect again later. `--subdir` names the directory of the bundle, when it is not `context`.
4. Commit `.claude/wiki/wiki.json`.
5. Fill in [`AGENTS.md`](AGENTS.md).

## Change the wiki

The whole connection is one file, [`.claude/wiki/wiki.json`](.claude/wiki/wiki.json):

```json
{ "wiki": "https://github.com/OWNER/REPO.git#subdir=context", "page": "projects/SLUG.md" }
```

Run `connect.py` again with a different repository, or change the file. `&branch=NAME` after the subdirectory reads a branch that is not the default branch. `python3 .claude/wiki/connect.py --show` prints the connection.

## What is here

```
AGENTS.md                the contract for agents
.claude/settings.json    the hook, and the official `okf` plugin with the `okf-consume` skill
.claude/wiki/            connect.py, fetch.py (the hook), capture.py, wiki.json
.mcp.json                the Linear connector: the work is tracked in Linear
```

The commands need Python 3, `git` and `gh`. They need no package.
