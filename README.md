# Agent Wiki Intelligence

Local-first, read-only intelligence for a Git-backed Markdown knowledge base. This is a starter scaffold, not a finished service.

## Coding-agent handoff

Point your coding agent at this repository and ask it to read [AGENTS.md](AGENTS.md) and [IMPLEMENTATION.md](IMPLEMENTATION.md), inspect the existing code, then implement the milestones and open a focused pull request. The project intentionally does not publish briefings to the source wiki.

## Quick start (Python 3.11+, Git)

From this checkout, with a separate local clone of the source wiki:

```sh
python3 -m intelligence inventory --repo /path/to/wiki --posts-root source/content/_posts --ref HEAD
python3 -m unittest discover -s tests -v
```

The starter inventories tracked Markdown blobs at a single resolved Git revision, without reading or changing the working tree. It reports file paths and Git blob IDs only. Full document extraction, semantic indexing, synchronization, Docker, MCP and briefing delivery are planned, not implemented.

The source checkout, generated snapshots, indexes, credentials, and agent task history must stay outside this public code repository. Use local fixtures in tests. Do not expose the service to the internet by default.

## Upstream projects

- [Zvec-grep](https://github.com/zvec-ai/zvec-grep)
- [Zvec](https://github.com/alibaba/zvec)
