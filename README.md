# SI Super AI Agent

SI Super AI Agent is a dependency-free web agent with session memory, resilient provider fallback, a chat interface, GitHub automation, and local workspace tasks.
It includes smart provider routing and optional multi-model ensemble synthesis across OpenAI, Claude, and GitHub Models.

## Providers

- OpenAI
- Anthropic Claude
- GitHub Models

## Run

```bash
export OPENAI_API_KEY=...
# or
export ANTHROPIC_API_KEY=...
# or
export GITHUB_TOKEN=...

python3 server.py
```

Open `http://127.0.0.1:8080`.

## Configuration

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | OpenAI authentication |
| `ANTHROPIC_API_KEY` | Claude authentication |
| `GITHUB_TOKEN` or `GH_TOKEN` | GitHub Models and GitHub CLI authentication |
| `OPENAI_MODEL` | OpenAI model override |
| `ANTHROPIC_MODEL` | Claude model override |
| `GITHUB_MODEL` | GitHub Models model override |
| `DEFAULT_PROVIDER` | Default provider (`openai`, `claude`, or `github`) |
| `HOST` | HTTP bind host |
| `PORT` | HTTP port |

## Workspace and GitHub actions

The web UI exposes read-only local Git status and `gh repo view` actions. Provider credentials are only read by the server; they are never sent to the browser.
