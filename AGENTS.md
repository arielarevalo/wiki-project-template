# The contract of this project

This file is the contract for each agent that opens a session here. Replace this paragraph with one sentence that says what the project is.

## The wiki

Facts about the world, about the owner and about the inquiry are in the wiki of the owner, a different repository. They are not here. [`.claude/wiki/wiki.json`](.claude/wiki/wiki.json) names the wiki.

- At the start of a session, a hook puts the wiki in a cache and states its path. Read it there, with your file tools: the root index, then the index of a kind, then the page. It is read-only.
- The hook also states the page of this project in the wiki. Read it first. It holds the scope of the project and what was learned.
- This repository holds only what nothing outside this project would cite: code, run logs, working files. Do not copy a page of the wiki here. Name a page by its path in the wiki.
- When you learn a fact that the wiki must have, send it: `python3 .claude/wiki/capture.py SLUG < file`. The command opens a pull request that adds the file to the inbox of the wiki. Do not change the wiki in a different way from here.
- The test for where a thing goes: can something outside this project cite it? If yes, it goes to the wiki. If no, it stays here.

## The work

The work of this project is tracked in Linear, not in a file. Read the state there, through the Linear connector of the session. Do not keep a list of tasks in this repository.

## This project

State here what an agent must know to work in this repository: how to build, how to test, what not to touch.
