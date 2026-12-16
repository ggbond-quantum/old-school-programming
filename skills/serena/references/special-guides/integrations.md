# Integrations: Custom Agents, External Language Servers, Remote Exposure

Environment integrations around Serena. None of them is work-item work, and
none of them changes the memory boundary or the OSP role and edit rules.

## Custom agents

The official reference integration is Agno, a model-agnostic agent framework
that turns Serena into an agent independent of MCP (`SerenaAgnoToolkit`, see
`/src/serena/agno.py`). The setup installs Serena with extras, starts
`scripts/agno_agent.py`, and connects the Agno UI. Other frameworks
(`pydantic-ai`, `langgraph`, …) need only a small adapter from Serena's tools to
the framework's tool representation.

In the Agno UI, tool execution does not ask for permission, and the shell tool
can execute arbitrary code; tools must be disabled in the project configuration
for anything but a trusted local run.

OSP does not build custom agents: the host is already the agent, and this skill
keeps the memory boundary and the normal OSP tool rules.

## External language servers

SolidLSP — Serena's language-server framework — accepts a custom server through
`LanguageServerRegistry` and an `ExternalLanguageServerId`. Register either:

- programmatically, in a launch script that runs before Serena starts; or
- through a Python package exposing a `solidlsp.language_server_registration`
  entry point, installed in the same environment as Serena.

```toml
[project.entry-points."solidlsp.language_server_registration"]
example = "myls:register_myls"
```

The registered key then appears in `language_servers` in `project.yml` like any
built-in language server. Registration is environment setup, not work-item work;
once registered, the normal OSP tool rules still apply.

## ChatGPT via MCPO and Cloudflare Tunnel

The official guide exposes a local Serena server over HTTP with `mcpo`, tunnels
it with `cloudflared`, and connects it as a ChatGPT Custom GPT with bearer
authentication:

```text
uvx mcpo --port 8000 --api-key <YOUR_SECRET_KEY> -- \
  serena start-mcp-server --context chatgpt --project $(pwd)
cloudflared tunnel --url http://localhost:8000
```

The GPT imports `<cloudflared_url>/openapi.json` (no trailing slash) as its
schema.

Security warning: the exposed agent can read and write files and run arbitrary
shell commands, giving ChatGPT the powers of a remote developer on the machine.
Never expose the API key, expose the server only when needed, and disable
dangerous tools in the configuration before exposure:

```yaml
excluded_tools:
  - execute_shell_command
read_only: true
```

OSP does not expose Serena remotely. If an environment ever does, the two
settings above are the minimum, and the exposure itself stays environment setup.

## Source

Official guides, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/custom_agent.html>,
<https://oraios.github.io/serena/03-special-guides/external_language_server_registration.html>,
and <https://oraios.github.io/serena/03-special-guides/serena_on_chatgpt.html>.
