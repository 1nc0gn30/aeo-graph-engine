<div align="center">

# AEO Graph Engine

Schema.org `@graph` compiler, `llms.txt` / `ai.txt` generator, crawler auditor, and MCP server with a local Studio UI.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-green?style=flat-square)](pyproject.toml)
[![Version 2.3.0](https://img.shields.io/badge/Version-2.3.0-orange?style=flat-square)](package.json)
[![Tests 262](https://img.shields.io/badge/Tests-262 passing-lightgrey?style=flat-square)](tests/)

| Tests | CLI commands | API routes | Dependencies |
| :---: | :---: | :---: | :---: |
| 262 (`tests/`, 32 files) | 20+ via `aeo` | 18 under `/api/*` | 0 (stdlib only) |

</div>

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/aeo-graph-engine.git
cd aeo-graph-engine
pip install -e .
python3 server.py --port 8127
```

Open `http://127.0.0.1:8127` in a browser. The server binds `127.0.0.1:8127` by default (`--host` / `--port` override).

```bash
aeo scan https://example.com --format json
aeo check . --min-score 80
aeo serve --host 127.0.0.1 --port 8127
```

## How It Fits Together

```mermaid
flowchart LR
    CLI["aeo CLI (cli.py)"] --> CORE["core.py: graph + llms.txt + ai.txt + robots.txt"]
    CORE --> SCAN["scanner.py + crawler.py + bot_inspector.py"]
    SCAN --> OUT["dist/: schema.jsonld, llms.txt, ai.txt, robots.txt"]
    CLI --> SRV["ui_server.py :8127 + public/ Studio"]
    CLI --> MCP["mcp_server.py (stdio)"]
    SRV --> API["/api/* REST endpoints"]
```

## CLI & API

| CLI | REST endpoint | Input → Output |
| :--- | :--- | :--- |
| `aeo scan <url>` | `POST /api/scan`, `/api/scan-html` | URL or HTML → score report |
| `aeo prompt "<desc>" --output-dir ./dist` | `POST /api/generate` | Description → `@graph`, `llms.txt`, `ai.txt`, `robots.txt` |
| `aeo --generate-all --output-dir ./dist` | `POST /api/generate` | Flags → full bundle on disk |
| `aeo check <target> --min-score 80` | — (local gate via `ci_gate.py`) | Path or URL → pass/fail |
| `aeo bot-audit <url>` | `POST /api/bot-audit` | URL → per-bot allow/block table |
| `aeo compare <url_a> <url_b>` | `POST /api/compare` | Two URLs → side-by-side scores |
| `aeo crawl <sitemap>` | `POST /api/crawl-sitemap` | Sitemap → multi-page coverage |
| `aeo knowledge-graph <file>` | `POST /api/knowledge-graph` | HTML/Markdown → SPO triplets |
| `aeo claims <file>` | `POST /api/claims`, `/api/claim-matrix` | HTML → claim-evidence matrix |
| `aeo simulate <url> --query "..."` | `POST /api/simulate-citation` | URL + query → citation score |
| `aeo framework <name> --output-dir ./out` | `POST /api/export-framework` | Preset → Next.js/Astro/Nuxt snippet |
| `aeo serve --port 8127` | `GET /health`, `/api/health`, `/api/status` | — → Studio at `127.0.0.1:8127` |
| `aeo mcp` / `aeo mcp --tools` | `GET /api/mcp/config` | — → stdio server / client JSON |
| `aeo fix <url>` / `aeo report <target>` | `POST /api/remediate`, `/api/report`, `/api/export-zip` | Audit → patched files / ZIP |
| `aeo visual <bundle>` | `POST /api/visualize-schema` | JSON-LD → nodes/edges diagram |
| `aeo init [dir]` / `aeo extract <file>` | `POST /api/discover`, `/api/schema`, `/api/inject` | Project/HTML → config / tags |

Node entry points (`package.json` v2.3.0): `aeo` and `aeo-graph` → `bin/aeo-graph.js`; `npm start` / `npm run serve` serve `:8127`. Python entry points (`pyproject.toml`): `aeo`, `aeo-engine`; requires Python `>=3.9`.

## Verification

```bash
PYTHONPATH=src python3 -m pytest -q
PYTHONPATH=src python3 -m aeo_graph_engine.cli --test
```

<details>
<summary>Repository tree</summary>

```text
aeo-graph-engine/
├── server.py                 # Loopback entrypoint (127.0.0.1:8127)
├── bin/aeo-graph.js          # Node CLI / UI / desktop launcher
├── bin/aeo-graph-engine-tui  # Terminal dashboard launcher
├── public/                   # Browser Studio UI
├── src/aeo_graph_engine/
│   ├── core.py / validator.py / injector.py
│   ├── scanner.py / crawler.py / bot_inspector.py
│   ├── knowledge_graph.py / claim_evidence_matrix.py
│   ├── citation_simulator.py / framework_exporter.py
│   ├── ci_gate.py / mcp_server.py / ui_server.py / cli.py
├── tests/                    # 32 files, 262 tests
├── docs/ / examples/ / scripts/
├── package.json (2.3.0) / pyproject.toml / Makefile
└── LICENSE (MIT)
```

</details>

## License

MIT — see [LICENSE](LICENSE). By Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) / NullAI Platform ([nullai.tech](https://nullai.tech)).
