# Wiki Project Template

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A GitHub template for the repository of one project, connected to a personal wiki made from [wiki-template](https://github.com/arielarevalo/wiki-template).

The wiki is the one place for what you know, want and decide. A project repository should not copy it, and should not go without it. This template gives a project a read path, a write path and a contract, with nothing installed and nothing configured by a local path.

## Features

- **Read.** At the start of each session, a hook gets the wiki into a cache with the GitHub login of the machine, and tells the agent where it is, which page belongs to this project, and what the root index holds. The agent reads the wiki with its own file tools.
- **Write.** One command sends the wiki a file for its inbox, as a pull request. A project never edits a page of the wiki.
- **One file of config.** `.claude/wiki/wiki.json` is the whole connection. Change it to read a different wiki.
- **Stateless.** The cache is not state: delete it, and the next session makes it again. A clone of the project works on any machine that is signed in to GitHub.
- **A contract for agents.** [`AGENTS.md`](AGENTS.md) says what goes in the wiki and what stays in the project.
- **Works with any OKF bundle on GitHub.** The wiki does not have to come from wiki-template. It needs an `index.md` with `okf_version`.

## Usage

### Prerequisites

- Python 3.9 or higher. The commands need no package
- `git`, and the [GitHub CLI](https://cli.github.com/), signed in: `gh auth login`
- An agent that reads `AGENTS.md`. The hook is written for [Claude Code](https://claude.com/claude-code)

### Create a project

```bash
gh repo create my-project --template arielarevalo/wiki-project-template --private --clone
cd my-project
python3 .claude/wiki/connect.py OWNER/MY-WIKI --page projects/SLUG.md
git add .claude/wiki/wiki.json && git commit -m "Connect to the wiki"
```

- `--page` is the page of this project in the wiki, below the bundle root. Make the page in the wiki first, or leave the option out and connect again later.
- `--subdir` is the directory of the bundle in the wiki. The default is `context`.
- `--branch` reads a branch that is not the default branch.

`connect.py` gets the wiki one time to test the connection, and checks that the bundle and the page are there, before it writes the config.

Then fill in [`AGENTS.md`](AGENTS.md), and replace [`LICENSE`](LICENSE) with the license of your project.

### Change the wiki

Run `connect.py` again with a different repository, or change the file:

```json
{ "wiki": "https://github.com/OWNER/REPO.git#subdir=context", "page": "projects/SLUG.md" }
```

`python3 .claude/wiki/connect.py --show` prints the connection.

### Send the wiki a fact

```bash
python3 .claude/wiki/capture.py short-name < note.md
python3 .claude/wiki/capture.py short-name "The text of the capture."
```

The command writes nothing on the machine. It makes a branch in the wiki, adds `inbox/<date>-<short-name>.md`, and opens a pull request. A session in the wiki ingests the file.

## What's Included

```
AGENTS.md                the contract for agents
.claude/settings.json    the hook, and the official `okf` plugin with the `okf-consume` skill
.claude/wiki/
  connect.py             connect this project to a wiki
  fetch.py               the hook of the start of a session
  capture.py             send a file to the inbox of the wiki
  common.py              the config, and git with the login of `gh`
  wiki.json              the connection
.mcp.json                the Linear connector: the work is tracked in Linear, not in a file
```

## Design

- **A project is not a wiki.** The test for where a thing goes: can something outside this project cite it? If yes, it goes to the wiki. If no, it stays here.
- **GitHub owns the life of a repository.** The wiki mints no project repository and keeps no list of them. A project connects itself.
- **The connection is a dependency declaration.** OKF defines the bundle as the unit of distribution and leaves the consumer side open. `wiki.json` is the small part that a consumer needs: which bundle, where, and at which branch.
- **Files, not a server.** An agent reads Markdown well. The indexes and the reverse links of the wiki do the navigation.
- **A created project gets no updates from this template.** It owns its copy of the commands.

## License

[MIT](LICENSE). The license covers the template. Replace it with the license of your project.
