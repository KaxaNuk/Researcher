# An MCP tool or server

A server of the home's own, in `.apm/mcp/`, only when a script a skill calls is not enough. The
package's pieces are never edited in a home: what they do is improved in the package. Then:

- Standard library, stdio, no network unless the task is the network, and read-only unless the
  owner said what it may write.
- It never returns a note marked `restricted`, and passes `sensitivity` through.
- `# layer: own` among its first lines, as every piece says its layer.
- Registered by hand, as a block under `dependencies.mcp` in the home's `apm.yml` — `name`,
  `registry: false`, `transport: stdio`, `command`, `args` — then the home installed for the user.
  Never `apm mcp install` run in the home: it writes each assistant's settings inside the folder
  and rewrites `apm.yml` without its comments.
- It starts with that install, with no approval step of its own, so the go on its draft is the
  approval: say what it runs and what it can read.
- A third-party server is shown first with what it brings, what it can read and where it sends
  anything, and pinned to a version.
