# MVP implementation brief

## Architecture

Source Git revision -> deterministic inventory and metadata extraction -> local semantic index -> validated immutable generation -> transport-independent retrieval tools -> optional MCP -> independent agent briefing.

A separate host-side job detects a new source main commit. The website and intelligence pipelines are independent; either can report a different served revision. Do not alter the existing website deployment to ship the MVP. Initially use an operator-run refresh command or a systemd timer; document an optional post-deploy trigger later.

## Milestone 1: deterministic scan and compatibility audit

- Read only the configured posts subtree at a resolved Git commit. No mutable-worktree/commit mixing. Count all tracked regular Markdown blobs, and account for every success, failure and exclusion. Include explicit parse errors; do not silently skip malformed files.
- Parse front matter, title, heading structure, category/path, lifecycle/status, stated dates/deadlines, TODO markers, links, Git creation/update activity, and content hash. Use a safe YAML parser if needed; define accepted schema and test the actual wiki conventions. Treat timestamps consistently (UTC for events, configurable display zone).
- Keep raw facts separate from heuristic priority signals. Include unmarked and old articles in the inventory; do not equate scan coverage with semantic understanding. Report unsupported structures, ambiguous status, dates, broken links, exclusions and duplicates. Measure actual corpus coverage on the operator's machine and produce an audit report.
- Do not infer task completion from missing, renamed, or inactive articles. Use stable task identifiers and explicit evidence; task/briefing state belongs to the consuming agent or a separate optional ledger.

## Milestone 2: semantic retrieval

- Evaluate Zvec-grep as the first adapter; pin a verified compatible version and record license, supported platforms, dependencies, embedding model and index format. Do not invent its invocation API. If blocked, expose a clearly labeled lexical fallback, not fake semantic search.
- Index heading-aware chunks with source path, title, heading, line range, chunk ID, blob ID and source revision. Prefer hybrid lexical + vector retrieval if the upstream supports it. Bound excerpt size, result count and pagination.
- Preserve deterministic inventory independently. Semantic retrieval is not the sole coverage mechanism. Verify paraphrase retrieval, exact identifiers, stale/deleted text removal, and access boundaries using synthetic documents.

## Milestone 3: refresh and deployment

- Define refresh inputs: read-only source checkout or managed mirror, ref, posts subtree, writable private data directory and configured local embedding model. Use a read-only deploy key only if a separate sync job needs GitHub; never bake credentials into the image.
- Compare resolved source SHA against last successful generation. Identical revision/configuration is a no-op. Detect new, edited, deleted and renamed documents; use hashes for incremental updates where supported. A full rebuild is an acceptable first implementation if explicitly labeled. Rebuild when schema/model/config changes.
- Build a staged generation and validate counts, manifest and query smoke tests. Atomically switch active pointer only on success; retain the last known-good generation. Serialize refreshes; handle restart and cleanup. Readers pin a generation for a request.
- Manifest: schema version, source SHA, built_at, embedding model/version, adapter version, index format, documents expected/indexed/failed/excluded, generation ID and coverage. Status distinguishes unknown latest, latest known, indexed and served SHA plus errors and timestamps.
- Docker Compose: separate read-only retrieval service and explicit refresh job; non-root user, read-only source mount, private persisted index volume, minimal permissions, no Docker socket or host secrets. Bind loopback if using HTTP. Provide .env.example with placeholders, health check, startup/refresh/rollback instructions. Do not commit generated data or upload artifacts from the real corpus.

## Milestone 4: retrieval interface

Implement core Python functions first, then a thin optional MCP server (official Python SDK; verify current API). MCP descriptions and schemas should be short. Proposed operations:

| Tool | Purpose |
| --- | --- |
| get_index_status() | Revision, freshness, coverage, last refresh error and supported retrieval modes |
| get_corpus_summary(cursor, limit) | Aggregate counts, category/status gaps and paginated compact inventory |
| search(query, mode, limit, cursor) | Bounded semantic/hybrid/lexical results with provenance |
| get_article(article_id, start_line, max_lines) | Bounded source excerpt by known ID; never arbitrary filesystem paths |
| get_recent_changes(days, cursor, limit) | Added/edited/deleted/renamed metadata and Git evidence |

Set server-side hard caps (e.g. 20 hits, 500-character excerpts, 100 article lines, 90-day change window); reject invalid inputs and unknown IDs. Return source SHA and generation ID with results. Treat cursor/generation mismatch as an explicit retry. Never return credentials, absolute host paths or raw Git author email addresses. No write or refresh tools. Test traversal, symlink handling, prompt injection in source data, large queries and malformed inputs.

## Milestone 5: agent skill

Use skills/daily-triage/SKILL.md as initial handoff. Daily and weekly results live with the calling agent, not the wiki. Provide a generic example client and document how to test local MCP before exploring remote connectivity for individual bot platforms. Do not assume any cloud bot can reach a LAN address.

## Acceptance gates

- Unit and fixture integration tests run from a fresh clone; all tracked Markdown accounted for, including malformed or excluded documents.
- Simulated Git revisions cover add/edit/delete/rename, unchanged refresh, failed refresh and last-good rollback; readers never mix revisions.
- Semantic paraphrase retrieval demonstrated against the real verified adapter; lexical fallback clearly identified.
- MCP smoke test discovers the five tools and retrieves bounded evidence. No arbitrary paths or write capability; service not publicly exposed by default.
- Docker build/compose smoke test, reproducible documented local installation and a real-corpus audit command; actual private corpus test is an operator gate.
- Deliver focused PR with tested commands, results and explicit unverified items. No auto-merge or deployment.
