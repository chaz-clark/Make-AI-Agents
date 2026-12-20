---
platform: Google Gemini
label: google_agents_overview
source_url: https://aistudio.google.com/docs/agents
last_fetched: 2026-12-20
fetch_status: success
notes: ""
---

> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Agents overview

Managed agents on the Gemini API give you a configurable agent
harness. A single API call provisions a Linux sandbox where the agent reasons,
executes code, manages files, and browses the web autonomously.

[Quickstart](/docs/managed-agents-quickstart) — Make your first agent call, stream responses, and build a custom agent.

[Antigravity Agent](/docs/antigravity-agent) — Capabilities, tools, multimodal input, and pricing for the default agent.

[Agents in AI Studio](/docs/aistudio-agents) — Observe and manage deployed agents in the dashboard, or prototype in Playground.

> **Tip:**
> 
> **Observe and manage deployed agents visually:** See the [Managed Agents Dashboard](/docs/agents#managed-agents-dashboard) section below or the [Agents in Google AI Studio guide](/docs/aistudio-agents#managed-agents-dashboard).

## Available managed agents {#managed-agents}

*   **[Antigravity agent](/docs/antigravity-agent)**: General-purpose managed
    agent built with Gemini Hydrogen. Runs code, manages files, and searches the
    web inside a secure Linux sandbox hosted by Google. You can extend it with
    your own instructions, skills, and data to
    [build a custom agent](/docs/custom-agents).

* **[Deep Research](/docs/deep-research)**: Autonomous research agent
  that plans, executes, and synthesizes multi-step research tasks for use
  cases like market analysis, due diligence, and literature reviews.


To invoke and manage Gemini managed agents directly from the shell or CI
pipelines without adding an SDK dependency, use the [Gemini API CLI](/docs/cli)
(`gemini-api`).

## Managed Agents Dashboard {#managed-agents-dashboard}

Every managed agent you create through the API or CLI appears under **Observe >
Agents** in Google AI Studio on the
[Managed Agents Dashboard](https://aistudio.google.com/agent-dashboard). Use the
dashboard to manage and observe deployed agents without writing custom tooling:

*   **Configuration**: Inline-edit an agent's display name, description, model,
    system instructions, built-in tools, and custom function tools, and view
    configured MCP servers.
*   **Triggers**: Create, edit, and delete scheduled (Cron) and Webhook
    triggers, and run scheduled (Cron) triggers on demand to test end-to-end
    execution.
*   **Interactions**: Review recent agent runs with structured turns, tool
    calls, token usage, and linked triggers.
*   **Files & environment**: Browse persistent `/workspace` files in the agent's
    sandboxed Linux environment.
*   **Network & credentials**: Verify outbound network allowlists and bound
    write-only credentials.

For a full walkthrough of every tab, see
[Agents in Google AI Studio](/docs/aistudio-agents#managed-agents-dashboard).

## Security and best practices {#security-best-practices}

> Note: Managed agents are in **Public Preview**. Review the agent's actions and
> outputs before relying on them in sensitive workflows.

Every agent runs in a sandboxed environment that is isolated at the OS level.
The sandbox has unrestricted outbound network access by default. You can
restrict or disable network access using an allowlist.

### Network access {#network-access}

By default, environments have unrestricted outbound network access. Use a
`network` allowlist to restrict outbound traffic to specific domains or
wildcard patterns. For configuration details, see
[Network Allow List](/docs/aistudio-agents#network-allow-list) (AI
Studio) or [Network rules](/docs/custom-agents#with-network-rules)
(API).

### External tools and APIs {#external-tools-and-apis}

You can connect external tools and APIs to extend the agent. Only use tools
from trusted sources and scope permissions to the minimum required. Store
secrets as managed credentials and reference them by ID, so the egress proxy
injects them at request time and they are never exposed inside the sandbox. The agent may use any credential it has access to,
so only provide credentials whose full scope you are willing to grant.

* Use least-privilege service accounts or API keys.
* Prefer short-lived tokens over long-lived keys.
* Only provide credentials whose full scope you are willing to grant.
* Rotate credentials on a regular schedule.

For the credential types and management operations, see
[Credentials](/docs/agent-credentials). You can also set headers inline on an
allowlist rule, see [Network
configuration](/docs/agent-environment#network-configuration).

### Human oversight {#human-oversight}

Always verify outputs (generated code, data transformations, configuration
changes) before deploying them, especially for tasks that modify data or
interact with external systems.

## Pricing {#pricing}

Managed agents use a pay-as-you-go model based on Gemini model tokens and tool usage. A single interaction can trigger multiple reasoning loops, typically consuming 100k to 3M tokens. Environment compute is **not billed** during the preview. See [estimated costs](/docs/antigravity-agent#availability-and-pricing) for per-task breakdowns.

<table>
<thead>
<tr>
<th>

Feature

</th>
<th>

Model

</th>
<th>

Tools

</th>
</tr>
</thead>
<tbody>
<tr>
<th>

[Gemini Deep Research agent](/docs/deep-research)

</th>
<th>

All model inference is charged at standard Gemini list rates, including
input,    
output, and intermediate input / reasoning tokens generated during agentic    
loops.

</th>
<th>

Tool usage fees apply per existing pricing structure, maintaining standard   
distinctions for Search Grounding (retrieved tokens excluded) versus    
Url_context / File Search (retrieved tokens included in all other tools).

</th>
</tr>
<tr>
<td>

[Managed agents in Gemini API](/docs/agents)

</td>
<td>

All model inference is charged at standard Gemini list rates, including
input,    
output, and intermediate input / reasoning tokens generated during agentic    
loops.

</td>
<td>

Environment compute (CPU, memory, sandbox execution) is not billed during
the preview period.

</td>
</tr>
<tr>
<td>

[Antigravity Agent](/docs/antigravity-agent)

</td>
<td>

All model inference is charged at standard Gemini list rates, including
input,    
output, and intermediate input / reasoning tokens generated during agentic    
loops.

</td>
<td>

Environment compute (CPU, memory, sandbox execution) is not billed during
the    
preview period.

</td>
</tr>
</tbody>
</table>

## Limits {#limits}

| Limit | Description |
| :--- | :--- |
| **Environment Lifetime** | Environments are permanently deleted after 7 days of inactivity. |
| **VM Spin-down** | VMs shut down after a brief period of inactivity to conserve resources. The next request restores the state (with a cold start). |
| **Pre-installed Software** | Ubuntu-based environment with Python 3.12 and Node.js 22. For more information on the environment's base image, see [Pre-installed software](/docs/agent-environment#pre-installed-software). |
| **Max agents** | You can have up to 1,000 managed agents. |

## Agent frameworks {#agent-frameworks}

You can also build agents with Gemini using these frameworks and SDKs:

* [**LangChain / LangGraph**](/docs/langgraph-example): Build
  stateful, complex application flows and multi-agent systems using graph
  structures.

* [**LlamaIndex**](/docs/llama-index): Connect Gemini agents to
  your private data for RAG-enhanced workflows.

* [**CrewAI**](/docs/crewai-example): Orchestrate collaborative,
  role-playing autonomous AI agents.

* [**Vercel AI SDK**](/docs/vercel-ai-sdk-example): Build
  AI-powered user interfaces and agents in JavaScript/TypeScript.

* [**Google ADK**](https://google.github.io/adk-docs/get-started/python/): An
  open-source framework for building and orchestrating interoperable AI
  agents.

*   [**Genkit**](https://genkit.dev): Build full-stack AI apps and agents in
    TypeScript, Go, Python, and Dart.

* [**Antigravity SDK**](https://antigravity.google/product/antigravity-sdk): Build
  autonomous AI agents using the same tools, agent loop, and context
  management that power Google Antigravity, programmable in Python.
