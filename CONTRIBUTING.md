# Contributing

This project is actively maintained and welcomes contributions.

## Areas where help is welcome

- **Stage models** -- better stage definitions beyond idea/building/pilot/live/scaling
- **Compounding analysis** -- smarter detection of cross-vertical actions
- **Visualization** -- a simple terminal chart of vertical progress over time
- **Integrations** -- import from project management tools (Linear, Jira, GitHub Projects)
- **Real-world configs** -- example YAML files for different company types (SaaS, marketplace, data company)

## How to contribute

1. Fork the repo
2. Create a branch (`feat/your-feature` or `fix/your-fix`)
3. Add tests for new functionality
4. Run `python -m pytest tests/` to verify
5. Open a PR with a clear description of what and why

## Code style

- Keep it simple. Minimal dependencies (just PyYAML).
- SQLite for history. No ORMs.
- Tests should be fast.

## Context

This tool was extracted from a public record intelligence platform that processes data across five verticals (infrastructure leases, municipal financial signals, insurance filings, mineral rights, probate). If you're interested in civic tech, multi-product systems, or government data infrastructure, reach out.

[Matt MacDonald](https://www.linkedin.com/in/mattmacdonald2/) | [GitHub](https://github.com/driki)
