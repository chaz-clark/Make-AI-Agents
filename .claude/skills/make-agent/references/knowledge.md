# The agent's knowledge

Knowledge is what the agent must know that the code doesn't say. Put each piece where it costs least and still gets read when needed.

## Where it goes

| Knowledge | Place |
|---|---|
| Needed every session: the goal, boundaries, rules, key terms | AGENTS.md (short) |
| The behavioral and Toyota discipline | `knowledge/behavioral-discipline.md`, named in AGENTS.md's rules |
| Needed for some tasks: domain facts, policies, playbooks | a knowledge file, listed in AGENTS.md's knowledge index with when to read it |
| How to do a task | a skill, not knowledge |
| Vendor documentation for the people building agents | `source-docs/`, never loaded by the running agent |
| Lessons from surprises | `knowledge/learned/`, through `record-lesson` |

## Three shapes

Pick the shape before writing:
- **Reference:** a lookup (glossary, policy table, API facts). Entries are independent; the agent looks one up. Name the source of each fact so answers can cite it.
- **Identity:** who the agent is: a small, numbered set of principles with when each applies. The discipline file is the example; most agents need no other.
- **Procedural:** what to do in scenario X. These are usually skills now; keep a playbook file only for a hosted agent that can't load skills.

## Rules

- One topic per file, named for the topic, with a `When to load` line in the AGENTS.md index.
- Per agent unless several agents need it unchanged; a shared file is a coupling point.
- Small files go in the context; big ones are read when needed. Over a few thousand words, split it or make it searchable.
- Every file has a source and a last-checked date. Knowledge without a source is opinion.
- Knowledge that changes weekly belongs in a tool (an MCP server or a script), not a file.
- A knowledge file nothing indexes is never read: list it in AGENTS.md's knowledge index or a skill, or delete it.
- For answers that cite sources, check the platform: Anthropic's citations can't be combined with structured output, for example.
