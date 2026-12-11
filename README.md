# software-architecture-mcp

An MCP server that serves a step-by-step software architecture guide as Skills (`SKILL.md` plus `references/*.md`). It takes you from a requirements text to a justified architecture: dominant quality attributes and scenarios, an architectural style, tactics, ADRs with trade-offs, patterns and technologies, a UML component view, an alternative architecture and a design review.

The guide is built on Bass, Clements and Kazman's *Software Architecture in Practice*, *Views and Beyond*, and the common catalogue of architectural styles.

## The method

`skills/architecture-build-guide/SKILL.md` is the entry point. It has ten steps:

0. Ground yourself in the vocabulary (functional requirement vs quality attribute vs constraint)
1. Read the requirements actively (label phrases A / R / ADR / T, write assumptions)
2. Identify the 1-2 dominant quality attributes, each with fact -> theory -> conclusion and a 6-part scenario
3. Choose an architectural style and say why the others were discarded
4. Select tactics: attribute -> category -> tactic
5. Record about three ADRs, each with a (+) and a real (-)
6. Map tactics to patterns, then to technologies
7. Document a view (UML component diagram), coherent with everything above
8. Evaluate an alternative architecture with trade-offs per attribute
9. Review with the checklist

## Skills

| Skill | What it covers |
|---|---|
| `architecture-build-guide` | The master workflow, argumentation method, walkthrough, review checklist, pitfalls |
| `architecture-fundamentals` | What architecture is, the architect role, decisions and trade-offs, concept Q&A, glossary |
| `architecture-quality-attributes` | Attributes and scenarios, tactics overview, one file per attribute with its full tactic tree |
| `architecture-decision-records` | ADR format, catalogue of reusable decisions, complete ADR examples |
| `architecture-styles-patterns` | The five styles, patterns, technology -> tactic mapping |
| `architecture-views-uml` | Structures and views (Views and Beyond), UML component diagram procedure |
| `architecture-case-studies` | Example systems designed end to end (Agrotrack, MediTurno, RedObra, Biblioteca, AeroCarga, mini-cases) and a practice method |

`[ASSUMPTION]` marks invented numbers; `[BEYOND THIS GUIDE]` marks material outside the guide's core method. Spanish terms appear in parentheses next to key concepts.

## Running the server

The server exposes one tool, `architecture_skills`, with the actions `list_skills`, `read_skill`, `list_skill_resources`, `read_skill_resource_uri`, `read_skill_resource_uri_list` and `batch`. Resource URIs look like `architecture-skill-<skill>://references/<file>.md`.

```bash
cd server
uv venv && uv pip install -e ".[test]"
.venv/bin/python -m pytest          # path traversal, URI and link-rewrite tests, plus validation of every bundled skill
.venv/bin/python server.py          # stdio MCP server
```

MCP client configuration:

```json
{
  "mcpServers": {
    "software-architecture": {
      "command": "/absolute/path/to/software-architecture-mcp/server/.venv/bin/python",
      "args": ["/absolute/path/to/software-architecture-mcp/server/server.py"]
    }
  }
}
```

Set `ARCHITECTURE_SKILLS_RESOURCES` to serve a different folder that contains a `skills/` directory.

## License

The server code is adapted from [bzm-mcp](https://github.com/Blazemeter/bzm-mcp) (Copyright 2025 Perforce Software, Inc.) and is licensed under the Apache License 2.0; see [LICENSE](LICENSE). Modified files say so in their headers.
