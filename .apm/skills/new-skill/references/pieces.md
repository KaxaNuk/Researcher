# The pieces, and what each assistant receives

Checked with APM 0.33.0 on 2026-12-20. *Not checked* means nobody has tried it yet on that
assistant: try before promising.

| Need | Piece | Where in the home | Loaded |
| --- | --- | --- | --- |
| know-how applied when the work calls for it | skill | `.apm/skills/<name>/SKILL.md`, with `scripts/` and `references/` | by its description |
| one thing produced when asked by name | command | `.apm/prompts/<name>.prompt.md` | when the owner names it |
| a second reader with a tool boundary | agent | `.apm/agents/<name>.agent.md` | when called |
| a rule for certain files | instruction | `.apm/instructions/<name>.instructions.md` | always, for those files |
| a rule that must hold by construction | hook | `.apm/hooks/` | on its event, once the home is installed |
| a tool every assistant calls the same way | MCP server | `apm.yml`, `dependencies.mcp`; the code in `.apm/mcp/` | once the home is installed |

| Assistant | Skills | Commands | Agents | Instructions | Hooks | MCP |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Code | yes | yes | yes, boundary enforced | yes | not checked | configured for the user |
| Codex | yes | no — the skill carries the steps | yes, boundary dropped | by `apm compile` | not checked | configured for the user |
| Copilot | yes | yes | yes, boundary enforced | yes | not checked | configured for the user |
| Grok Build | yes | installed, not tried yet: follow the file where it is not listed | yes, boundary not checked | yes | not checked | not by APM: the skills read the files |
| Antigravity | yes | no — the skill carries the steps | no — the skill carries the steps | no | not checked | configured for the user |

*Configured* means APM wrote the server into that assistant's settings; whether the assistant then
calls it is to try in a new session of each.

So: **a skill reaches everyone.** Anything else gets a skill that carries the same steps, so no
assistant is left without it, and a read-only rule is written in an agent's body as well as its
frontmatter.

## Names

Lowercase, a to z, digits and hyphens. Never a name the package uses — check
`uvx --from apm-cli==0.33.0 apm deps list -g` and the package's `SKILLS.md`.
