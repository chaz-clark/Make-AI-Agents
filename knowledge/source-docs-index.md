---
name: source_docs_index
version: "1.0"
last_updated: 2026-12-23
description: Lookup table of the 104 cached platform documentation files in source_docs/.
shape: reference
generated_by: make_agent_knowledge v1.0 (dogfood pass 2026-05-13)
runtime_strategy: read_at_runtime
runtime_strategy_rationale: 104 rows × ~5 fields each exceeds the 8000-token embed threshold. Consumers retrieve at runtime via platform file primitives.
consumed_by:
  - update_agents/doc_analysis_agent.md
  - update_agents/merge_agent.md
companion_json_deprecated: "2026-07-08 - consolidated into YAML frontmatter per JSON purge"

facts:
  - id: agents_md_standard
    short_name: agents_md_standard
    platform: Open standards
    topic_keywords: "AGENTS.md open format, nested files, precedence, tool support"
    source_url: https://agents.md/
    runtime_strategy: platform_cached

  - id: agentskills_overview
    short_name: agentskills_overview
    platform: Open standards
    topic_keywords: "open Agent Skills standard, adopters, progressive disclosure"
    source_url: https://agentskills.io/home
    runtime_strategy: platform_cached

  - id: agentskills_specification
    short_name: agentskills_specification
    platform: Open standards
    topic_keywords: "SKILL.md format, frontmatter fields, scripts/references/assets, validation"
    source_url: https://agentskills.io/specification
    runtime_strategy: platform_cached

  - id: anthropic_advisor_tool
    short_name: anthropic_advisor_tool
    platform: Anthropic
    topic_keywords: "executor + advisor model pairing, tool parameters, billing, best practices"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool
    runtime_strategy: platform_cached

  - id: anthropic_agent_sdk
    short_name: anthropic_agent_sdk
    platform: Anthropic
    topic_keywords: "agent SDK, agent loop, subagents, sessions, hooks, compaction, permissions"
    source_url: https://code.claude.com/docs/en/agent-sdk/overview
    runtime_strategy: platform_cached

  - id: anthropic_agents
    short_name: anthropic_agents
    platform: Anthropic
    topic_keywords: "agent skills, progressive disclosure, skill authoring, enterprise governance, API integration (this is the Agent Skills overview)"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
    runtime_strategy: platform_cached

  - id: anthropic_citations
    short_name: anthropic_citations
    platform: Anthropic
    topic_keywords: "document content block, citations.enabled, cited_text, char/page/block indices, streaming citations_delta, incompatible with structured outputs"
    source_url: https://platform.claude.com/docs/en/build-with-claude/citations
    runtime_strategy: platform_cached

  - id: anthropic_files
    short_name: anthropic_files
    platform: Anthropic
    topic_keywords: "Files API beta (anthropic-beta files-api-2025-04-14), file_id in document/image blocks, 500MB/file 500GB/org, MIME types"
    source_url: https://platform.claude.com/docs/en/build-with-claude/files
    runtime_strategy: platform_cached

  - id: anthropic_managed_agents_multi_agent
    short_name: anthropic_managed_agents_multi_agent
    platform: Anthropic
    topic_keywords: "subagent delegation, dynamic workflows, session advisor, move from the coordinator type"
    source_url: https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration
    runtime_strategy: platform_cached

  - id: anthropic_managed_agents_overview
    short_name: anthropic_managed_agents_overview
    platform: Anthropic
    topic_keywords: "Managed Agents core concepts, when to use, beta access"
    source_url: https://platform.claude.com/docs/en/managed-agents/overview
    runtime_strategy: platform_cached

  - id: anthropic_managed_agents_quickstart
    short_name: anthropic_managed_agents_quickstart
    platform: Anthropic
    topic_keywords: "first Managed Agents session, SDK install, complete app"
    source_url: https://platform.claude.com/docs/en/managed-agents/quickstart
    runtime_strategy: platform_cached

  - id: anthropic_managed_agents_tools
    short_name: anthropic_managed_agents_tools
    platform: Anthropic
    topic_keywords: "built-in toolset, toolset configuration, custom tools"
    source_url: https://platform.claude.com/docs/en/managed-agents/tools
    runtime_strategy: platform_cached

  - id: anthropic_prompt_caching
    short_name: anthropic_prompt_caching
    platform: Anthropic
    topic_keywords: "cache_control ephemeral, 5m/1h TTLs, tools/system/messages prefix ordering, 4 breakpoints, pre-warming"
    source_url: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
    runtime_strategy: platform_cached

  - id: anthropic_skills_best_practices
    short_name: anthropic_skills_best_practices
    platform: Anthropic
    topic_keywords: "skill authoring principles, structure, descriptions, examples"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
    runtime_strategy: platform_cached

  - id: anthropic_skills_enterprise
    short_name: anthropic_skills_enterprise
    platform: Anthropic
    topic_keywords: "skill security review, evaluation, lifecycle, organizing and versioning at scale"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise
    runtime_strategy: platform_cached

  - id: anthropic_skills_quickstart
    short_name: anthropic_skills_quickstart
    platform: Anthropic
    topic_keywords: "using prebuilt Skills through the API, file download"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/quickstart
    runtime_strategy: platform_cached

  - id: anthropic_subagents
    short_name: anthropic_subagents
    platform: Anthropic
    topic_keywords: "AgentDefinition fields, parent_tool_use_id tracking, subagent invocation, stateless context, subagent resumption"
    source_url: https://code.claude.com/docs/en/agent-sdk/subagents
    runtime_strategy: platform_cached

  - id: anthropic_tool_use
    short_name: anthropic_tool_use
    platform: Anthropic
    topic_keywords: "tool_choice, fallback handling, strict mode, parallel tool use, tool runner, MCP tools"
    source_url: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
    runtime_strategy: platform_cached

  - id: claude_code_features_overview
    short_name: claude_code_features_overview
    platform: Anthropic
    topic_keywords: "choosing between CLAUDE.md, skills, subagents, hooks, MCP and plugins; context costs"
    source_url: https://code.claude.com/docs/en/features-overview
    runtime_strategy: platform_cached

  - id: claude_code_hooks
    short_name: claude_code_hooks
    platform: Anthropic
    topic_keywords: "hook events, configuration, input/output reference"
    source_url: https://code.claude.com/docs/en/hooks
    runtime_strategy: platform_cached

  - id: claude_code_hooks_guide
    short_name: claude_code_hooks_guide
    platform: Anthropic
    topic_keywords: "first hook, automation examples, prompt-based and agent-based hooks"
    source_url: https://code.claude.com/docs/en/hooks-guide
    runtime_strategy: platform_cached

  - id: claude_code_memory
    short_name: claude_code_memory
    platform: Anthropic
    topic_keywords: "CLAUDE.md files, rules, AGENTS.md handling, auto memory"
    source_url: https://code.claude.com/docs/en/memory
    runtime_strategy: platform_cached

  - id: claude_code_plugins
    short_name: claude_code_plugins
    platform: Anthropic
    topic_keywords: "what a plugin is, marketplaces, install scopes"
    source_url: https://code.claude.com/docs/en/plugins/overview
    runtime_strategy: platform_cached

  - id: claude_code_skills
    short_name: claude_code_skills
    platform: Anthropic
    topic_keywords: "skill locations, configuration, arguments, bundled skills, advanced patterns"
    source_url: https://code.claude.com/docs/en/skills
    runtime_strategy: platform_cached

  - id: claude_code_subagents
    short_name: claude_code_subagents
    platform: Anthropic
    topic_keywords: "custom subagents, configuration, forks, examples"
    source_url: https://code.claude.com/docs/en/sub-agents
    runtime_strategy: platform_cached

  - id: google_adk_2_0_overview
    short_name: google_adk_2_0_overview
    platform: Google ADK
    topic_keywords: "ADK 2.0 hub: graph, dynamic and collaborative workflows, language guides"
    source_url: https://adk.dev/2.0
    runtime_strategy: platform_cached

  - id: google_adk_2_0_python
    short_name: google_adk_2_0_python
    platform: Google ADK
    topic_keywords: "ADK Python 2.0 release, 1.x compatibility"
    source_url: https://adk.dev/2.0/adk-python
    runtime_strategy: platform_cached

  - id: google_adk_a2a
    short_name: google_adk_a2a
    platform: Google ADK
    topic_keywords: "Agent2Agent protocol hub page, 7 child page links (navigation only)"
    source_url: https://adk.dev/a2a
    runtime_strategy: platform_cached

  - id: google_adk_a2a_extension
    short_name: google_adk_a2a_extension
    platform: Google ADK
    topic_keywords: "ADK extension to A2A state propagation, artifact transfer, ADK metadata in AgentCard"
    source_url: https://adk.dev/a2a/a2a-extension
    runtime_strategy: platform_cached

  - id: google_adk_a2a_intro
    short_name: google_adk_a2a_intro
    platform: Google ADK
    topic_keywords: "A2A protocol overview, AgentCard, Skills, Messages, Tasks, RemoteA2aAgent"
    source_url: https://adk.dev/a2a/intro
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_consuming
    short_name: google_adk_a2a_quickstart_consuming
    platform: Google ADK
    topic_keywords: "Consume remote A2A agent (Python) RemoteA2aAgent, AGENT_CARD_WELL_KNOWN_PATH, task lifecycle"
    source_url: https://adk.dev/a2a/quickstart-consuming
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_consuming_go
    short_name: google_adk_a2a_quickstart_consuming_go
    platform: Google ADK
    topic_keywords: "Consume remote A2A agent (Go) — code samples"
    source_url: https://adk.dev/a2a/quickstart-consuming-go
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_consuming_java
    short_name: google_adk_a2a_quickstart_consuming_java
    platform: Google ADK
    topic_keywords: "Consume remote A2A agent (Java) — code samples"
    source_url: https://adk.dev/a2a/quickstart-consuming-java
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_exposing
    short_name: google_adk_a2a_quickstart_exposing
    platform: Google ADK
    topic_keywords: "Expose A2A agent (Python) AgentCard authoring, to_a2a wrapper, agent_executor, app_builder"
    source_url: https://adk.dev/a2a/quickstart-exposing
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_exposing_go
    short_name: google_adk_a2a_quickstart_exposing_go
    platform: Google ADK
    topic_keywords: "Expose A2A agent (Go) — code samples"
    source_url: https://adk.dev/a2a/quickstart-exposing-go
    runtime_strategy: platform_cached

  - id: google_adk_a2a_quickstart_exposing_java
    short_name: google_adk_a2a_quickstart_exposing_java
    platform: Google ADK
    topic_keywords: "Expose A2A agent (Java) — code samples"
    source_url: https://adk.dev/a2a/quickstart-exposing-java
    runtime_strategy: platform_cached

  - id: google_adk_bigquery_analytics
    short_name: google_adk_bigquery_analytics
    platform: Google ADK
    topic_keywords: "BigQuery Agent Analytics plugin, OpenTelemetry spans"
    source_url: https://adk.dev/integrations/bigquery-agent-analytics
    runtime_strategy: platform_cached

  - id: google_adk_context
    short_name: google_adk_context
    platform: Google ADK
    topic_keywords: "InvocationContext, context types, callbacks and tools"
    source_url: https://adk.dev/context
    runtime_strategy: platform_cached

  - id: google_adk_data_agents
    short_name: google_adk_data_agents
    platform: Google ADK
    topic_keywords: "Google Cloud Data Agents toolset, authentication"
    source_url: https://adk.dev/integrations/data-agent
    runtime_strategy: platform_cached

  - id: google_adk_multi_agents
    short_name: google_adk_multi_agents
    platform: Google ADK
    topic_keywords: "workflows hub (the multi-agents page moved to /workflows/)"
    source_url: https://adk.dev/workflows
    runtime_strategy: platform_cached

  - id: google_adk_sessions
    short_name: google_adk_sessions
    platform: Google ADK
    topic_keywords: "Session objects, SessionService implementations, lifecycle"
    source_url: https://adk.dev/sessions/session
    runtime_strategy: platform_cached

  - id: google_adk_skills
    short_name: google_adk_skills
    platform: Google ADK
    topic_keywords: "skills in ADK agents, structure, sources, validation"
    source_url: https://adk.dev/skills
    runtime_strategy: platform_cached

  - id: google_adk_streaming
    short_name: google_adk_streaming
    platform: Google ADK
    topic_keywords: "live and voice agents (the streaming page moved to /live/)"
    source_url: https://adk.dev/live
    runtime_strategy: platform_cached

  - id: google_adk_tools_integrations
    short_name: google_adk_tools_integrations
    platform: Google ADK
    topic_keywords: "catalog of ADK tools and integrations"
    source_url: https://adk.dev/integrations/
    runtime_strategy: platform_cached

  - id: google_agents_overview
    short_name: google_agents_overview
    platform: Google Gemini
    topic_keywords: "Gemini managed agents, security, pricing, limits, frameworks"
    source_url: https://aistudio.google.com/docs/agents
    runtime_strategy: platform_cached

  - id: google_antigravity_agent
    short_name: google_antigravity_agent
    platform: Google Gemini
    topic_keywords: "Antigravity agent capabilities, tools, function calling, MCP"
    source_url: https://aistudio.google.com/docs/antigravity-agent
    runtime_strategy: platform_cached

  - id: google_caching
    short_name: google_caching
    platform: Google Gemini
    topic_keywords: "cachedContent, implicit vs explicit caching, TTL/expire_time, min 1024 (Flash) / 4096 (Pro) tokens"
    source_url: https://aistudio.google.com/docs/caching
    runtime_strategy: platform_cached

  - id: google_coding_agents
    short_name: google_coding_agents
    platform: Google Gemini
    topic_keywords: "Gemini agent skills, docs MCP server, plugin, AGENTS.md rules"
    source_url: https://aistudio.google.com/docs/coding-agents
    runtime_strategy: platform_cached

  - id: google_deep_research_agent
    short_name: google_deep_research_agent
    platform: Google Gemini
    topic_keywords: "Deep Research agent, background runs, collaborative planning"
    source_url: https://aistudio.google.com/docs/deep-research
    runtime_strategy: platform_cached

  - id: google_files
    short_name: google_files
    platform: Google Gemini
    topic_keywords: "client.files.upload, file URI references, 48hr persistence, 50MB PDF / 2GB other, 20GB/project, >100MB threshold"
    source_url: https://aistudio.google.com/docs/files
    runtime_strategy: platform_cached

  - id: google_gemini_agentic
    short_name: google_gemini_agentic
    platform: Google Gemini
    topic_keywords: "function calling, parallel/compositional calling, thinking models, MCP, Google Search built-in tool"
    source_url: https://aistudio.google.com/docs/function-calling
    runtime_strategy: platform_cached

  - id: google_gemini_cli_skills
    short_name: google_gemini_cli_skills
    platform: Google Gemini
    topic_keywords: "Agent Skills in Gemini CLI, discovery tiers, managing skills"
    source_url: https://geminicli.com/docs/cli/skills/
    runtime_strategy: platform_cached

  - id: google_gems_overview
    short_name: google_gems_overview
    platform: Google Gemini
    topic_keywords: "Gem creation, 4 pillars (persona/task/context/format), knowledge files, system instructions, sharing"
    source_url: https://support.google.com/gemini/answer/15146780
    runtime_strategy: platform_cached

  - id: google_interactions_api
    short_name: google_interactions_api
    platform: Google Gemini
    topic_keywords: "Interactions API, chained turns, supported models and agents"
    source_url: https://aistudio.google.com/docs/interactions-overview
    runtime_strategy: platform_cached

  - id: google_managed_agents
    short_name: google_managed_agents
    platform: Google Gemini
    topic_keywords: "custom managed agents, environments, invocation overrides"
    source_url: https://aistudio.google.com/docs/custom-agents
    runtime_strategy: platform_cached

  - id: google_structured_output
    short_name: google_structured_output
    platform: Google Gemini
    topic_keywords: "response_mime_type, response_json_schema, JSON schema features, structured output vs function calling"
    source_url: https://aistudio.google.com/docs/structured-output
    runtime_strategy: platform_cached

  - id: google_system_instructions
    short_name: google_system_instructions
    platform: Google Gemini
    topic_keywords: "system instruction patterns, persona/task/context/format, best practices, Gemini 3 template"
    source_url: https://aistudio.google.com/docs/text-generation
    runtime_strategy: platform_cached

  - id: nous_hermes_agent
    short_name: nous_hermes_agent
    platform: Nous Research
    topic_keywords: "Hermes Agent, learning loop, self-created skills"
    source_url: https://hermesagent.com/docs
    runtime_strategy: platform_cached

  - id: openai_agents_class
    short_name: openai_agents_class
    platform: OpenAI
    topic_keywords: "Agent class, Agent.as_tool() (delegate_to_* peer), tool_use_behavior, dynamic instructions, output_type"
    source_url: https://openai.github.io/openai-agents-python/agents/
    runtime_strategy: platform_cached

  - id: openai_agents_sdk
    short_name: openai_agents_sdk
    platform: OpenAI
    topic_keywords: "agents, handoffs, guardrails, lifecycle hooks, tool_choice, structured output, MCP, multi-agent patterns"
    source_url: https://openai.github.io/openai-agents-python/
    runtime_strategy: platform_cached

  - id: openai_codex_agents_md
    short_name: openai_codex_agents_md
    platform: OpenAI
    topic_keywords: "how Codex discovers and layers AGENTS.md, fallback filenames"
    source_url: https://learn.chatgpt.com/docs/agent-configuration/agents-md
    runtime_strategy: platform_cached

  - id: openai_codex_skills
    short_name: openai_codex_skills
    platform: OpenAI
    topic_keywords: "building skills for ChatGPT and Codex, load locations, distribution, metadata"
    source_url: https://learn.chatgpt.com/docs/build-skills
    runtime_strategy: platform_cached

  - id: openai_file_search
    short_name: openai_file_search
    platform: OpenAI
    topic_keywords: "file_search Responses API tool, vector_store_ids, max_num_results, include=file_search_call.results, metadata filters, 22+ formats"
    source_url: https://developers.openai.com/api/docs/guides/tools-file-search
    runtime_strategy: platform_cached

  - id: openai_handoffs
    short_name: openai_handoffs
    platform: OpenAI
    topic_keywords: "Handoff object, tool_name_override (transfer_to_<agent_name>), on_handoff, input_filter, HandoffInputData, RECOMMENDED_PROMPT_PREFIX"
    source_url: https://openai.github.io/openai-agents-python/handoffs/
    runtime_strategy: platform_cached

  - id: openai_mcp
    short_name: openai_mcp
    platform: OpenAI
    topic_keywords: "MCP integration choices, hosted, HTTP and stdio servers"
    source_url: https://openai.github.io/openai-agents-python/mcp/
    runtime_strategy: platform_cached

  - id: openai_models
    short_name: openai_models
    platform: OpenAI
    topic_keywords: "model setup, non-OpenAI providers, mixing models, retries"
    source_url: https://openai.github.io/openai-agents-python/models/
    runtime_strategy: platform_cached

  - id: openai_multi_agent
    short_name: openai_multi_agent
    platform: OpenAI
    topic_keywords: "Agents-as-tools vs Handoffs decision matrix, LLM-orchestrated vs code-orchestrated, manager-style"
    source_url: https://openai.github.io/openai-agents-python/multi_agent/
    runtime_strategy: platform_cached

  - id: openai_running_agents
    short_name: openai_running_agents
    platform: OpenAI
    topic_keywords: "Runner.run/run_sync/run_streamed, max_turns/MaxTurnsExceeded, RunConfig, 4 persistence strategies, exception hierarchy"
    source_url: https://openai.github.io/openai-agents-python/running_agents/
    runtime_strategy: platform_cached

  - id: openai_sandbox_agents
    short_name: openai_sandbox_agents
    platform: OpenAI
    topic_keywords: "sandbox agent quickstart"
    source_url: https://openai.github.io/openai-agents-python/sandbox_agents/
    runtime_strategy: platform_cached

  - id: openai_sandbox_guide
    short_name: openai_sandbox_guide
    platform: OpenAI
    topic_keywords: "SandboxAgent options, sandbox clients, memory, composition"
    source_url: https://openai.github.io/openai-agents-python/sandbox/guide/
    runtime_strategy: platform_cached

  - id: openai_tracing
    short_name: openai_tracing
    platform: OpenAI
    topic_keywords: "Trace/Span, agent_span, handoff_span, parent_id (peer of Anthropic parent_tool_use_id), sensitive-data controls, 30+ integrations"
    source_url: https://openai.github.io/openai-agents-python/tracing/
    runtime_strategy: platform_cached

  - id: xai_collections
    short_name: xai_collections
    platform: xAI
    topic_keywords: "collections_search tool (RAG), citation URI collections://<collection_id>/files/<file_id>, peer of OpenAI file_search"
    source_url: https://docs.grok.com/developers/tools/collections-search
    runtime_strategy: platform_cached

  - id: xai_files
    short_name: xai_files
    platform: xAI
    topic_keywords: "chat with files, public URLs and file IDs, streaming"
    source_url: https://docs.grok.com/developers/model-capabilities/files/chat-with-files
    runtime_strategy: platform_cached

  - id: xai_grok_build
    short_name: xai_grok_build
    platform: xAI
    topic_keywords: "Grok Build terminal UI, install, headless runs"
    source_url: https://docs.grok.com/build/overview
    runtime_strategy: platform_cached

  - id: xai_grok_multi_agent_model_card
    short_name: xai_grok_multi_agent_model_card
    platform: xAI
    topic_keywords: "Grok 4.20 multi-agent model card 2M context, pricing $1.25/$0.20/$2.50 per 1M, 1800 RPM, 10M TPM, us-east-1 + eu-west-1, 6 aliases"
    source_url: https://docs.grok.com/developers/models/grok-4.20-multi-agent-0309
    runtime_strategy: platform_cached

  - id: xai_grok_skills
    short_name: xai_grok_skills
    platform: xAI
    topic_keywords: "Grok Build skills, directories, SKILL.md format, file scoping, invocation control"
    source_url: https://docs.grok.com/build/agents-window/skills
    runtime_strategy: platform_cached

  - id: xai_imagine
    short_name: xai_imagine
    platform: xAI
    topic_keywords: "image and video generation and editing"
    source_url: https://docs.grok.com/developers/model-capabilities/imagine
    runtime_strategy: platform_cached

  - id: xai_multi_agent
    short_name: xai_multi_agent
    platform: xAI
    topic_keywords: "agent_count=4 or 16, grok-4.20-multi-agent, leader-agent synthesis, use_encrypted_content, built-in-tools-only, Chat Completions incompatible"
    source_url: https://docs.grok.com/developers/model-capabilities/text/multi-agent
    runtime_strategy: platform_cached

  - id: xai_overview
    short_name: xai_overview
    platform: xAI
    topic_keywords: "4 APIs (Responses/Voice/Imagine Images+Video), grok-4.3, OpenAI-compat client, base URL https://api.x.ai/v1"
    source_url: https://docs.grok.com/overview
    runtime_strategy: platform_cached

  - id: xai_speech_to_text
    short_name: xai_speech_to_text
    platform: xAI
    topic_keywords: "speech-to-text API, streaming, redaction"
    source_url: https://docs.grok.com/developers/model-capabilities/audio/speech-to-text
    runtime_strategy: platform_cached

  - id: xai_text_to_speech
    short_name: xai_text_to_speech
    platform: xAI
    topic_keywords: "text-to-speech API, voices, speech tags"
    source_url: https://docs.grok.com/developers/model-capabilities/audio/text-to-speech
    runtime_strategy: platform_cached

  - id: xai_voice_agent
    short_name: xai_voice_agent
    platform: xAI
    topic_keywords: "speech-to-speech API, events, sessions, tools"
    source_url: https://docs.grok.com/developers/model-capabilities/audio/speech-to-speech
    runtime_strategy: platform_cached

  - id: github_copilot_agent_skills
    short_name: github_copilot_agent_skills
    platform: Microsoft/GitHub
    topic_keywords: "Copilot agent skills, where they work, sources of shared skills"
    source_url: https://docs.github.com/en/copilot/concepts/customizations/agent-skills
    runtime_strategy: platform_cached

  - id: github_copilot_plugins
    short_name: github_copilot_plugins
    platform: Microsoft/GitHub
    topic_keywords: "Copilot plugins, what they bundle, installing and sharing"
    source_url: https://docs.github.com/en/copilot/concepts/customizations/plugins
    runtime_strategy: platform_cached

  - id: github_copilot_custom_instructions
    short_name: github_copilot_custom_instructions
    platform: Microsoft/GitHub
    topic_keywords: "Copilot custom instruction types, AGENTS.md, precedence"
    source_url: https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions
    runtime_strategy: platform_cached

  - id: github_copilot_repo_instructions
    short_name: github_copilot_repo_instructions
    platform: Microsoft/GitHub
    topic_keywords: "repository-wide and path-specific instructions, AGENTS.md support"
    source_url: https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions
    runtime_strategy: platform_cached

  - id: vscode_agent_skills
    short_name: vscode_agent_skills
    platform: Microsoft/GitHub
    topic_keywords: "VS Code agent skills, locations, SKILL.md format, invocation"
    source_url: https://code.visualstudio.com/docs/agent-customization/agent-skills
    runtime_strategy: platform_cached

  - id: vscode_agent_plugins
    short_name: vscode_agent_plugins
    platform: Microsoft/GitHub
    topic_keywords: "VS Code agent plugins, plugin formats, marketplaces, workspace recommendations"
    source_url: https://code.visualstudio.com/docs/agent-customization/agent-plugins
    runtime_strategy: platform_cached

  - id: vscode_custom_instructions
    short_name: vscode_custom_instructions
    platform: Microsoft/GitHub
    topic_keywords: "VS Code instruction files, AGENTS.md, CLAUDE.md, scope"
    source_url: https://code.visualstudio.com/docs/agent-customization/custom-instructions
    runtime_strategy: platform_cached

  - id: vscode_hooks
    short_name: vscode_hooks
    platform: Microsoft/GitHub
    topic_keywords: "VS Code agent hooks, events, configuration"
    source_url: https://code.visualstudio.com/docs/agent-customization/hooks
    runtime_strategy: platform_cached

  - id: xai_grok_agents_window_plugins
    short_name: xai_grok_agents_window_plugins
    platform: xAI
    topic_keywords: "Grok Build (formerly Cursor) plugins, marketplace, components"
    source_url: https://docs.grok.com/build/agents-window/plugins
    runtime_strategy: platform_cached

  - id: xai_grok_agents_window_rules
    short_name: xai_grok_agents_window_rules
    platform: xAI
    topic_keywords: "Grok Build (formerly Cursor) project rules, AGENTS.md"
    source_url: https://docs.grok.com/build/agents-window/rules
    runtime_strategy: platform_cached

  - id: kiro_skills
    short_name: kiro_skills
    platform: Amazon
    topic_keywords: "Kiro agent skills, locations, format"
    source_url: https://kiro.dev/docs/skills
    runtime_strategy: platform_cached

  - id: kiro_powers
    short_name: kiro_powers
    platform: Amazon
    topic_keywords: "Kiro powers: bundled MCP, steering and hooks"
    source_url: https://kiro.dev/docs/powers
    runtime_strategy: platform_cached

  - id: kiro_steering
    short_name: kiro_steering
    platform: Amazon
    topic_keywords: "Kiro steering files, inclusion modes, AGENTS.md"
    source_url: https://kiro.dev/docs/steering
    runtime_strategy: platform_cached

  - id: kiro_hooks
    short_name: kiro_hooks
    platform: Amazon
    topic_keywords: "Kiro agent hooks, triggers and actions"
    source_url: https://kiro.dev/docs/hooks
    runtime_strategy: platform_cached

  - id: kiro_custom_agents
    short_name: kiro_custom_agents
    platform: Amazon
    topic_keywords: "Kiro custom agents and subagents"
    source_url: https://kiro.dev/docs/custom-agents
    runtime_strategy: platform_cached

  - id: agent_plugins_overview
    short_name: agent_plugins_overview
    platform: Open standards
    topic_keywords: "open Agent Plugins format, package layout, steering committee"
    source_url: https://agent-plugins.org/
    runtime_strategy: platform_cached

  - id: agent_plugins_specification
    short_name: agent_plugins_specification
    platform: Open standards
    topic_keywords: "Agent Plugins 1.1.0 spec: manifest, skills, mcp.json, hooks.json, extensions, conformance"
    source_url: https://agent-plugins.org/specification
    runtime_strategy: platform_cached

  - id: agent_plugins_build
    short_name: agent_plugins_build
    platform: Open standards
    topic_keywords: "building a minimal Agent Plugin, adding components"
    source_url: https://agent-plugins.org/plugin-authors/build-an-agent-plugin
    runtime_strategy: platform_cached

  - id: agent_plugins_clients
    short_name: agent_plugins_clients
    platform: Open standards
    topic_keywords: "clients that load Agent Plugins and which components each supports"
    source_url: https://agent-plugins.org/compatible-clients
    runtime_strategy: platform_cached

  - id: openai_codex_hooks
    short_name: openai_codex_hooks
    platform: OpenAI
    topic_keywords: "Codex hooks, PreToolUse, hooks.json, hook trust, blocking commands"
    source_url: https://learn.chatgpt.com/docs/hooks
    runtime_strategy: platform_cached

  - id: openai_codex_subagents
    short_name: openai_codex_subagents
    platform: OpenAI
    topic_keywords: "codex, subagents, custom agents, agent configuration, toml, parallel"
    source_url: https://learn.chatgpt.com/docs/agent-configuration/subagents
    runtime_strategy: platform_cached

  - id: claude_code_permission_modes
    short_name: claude_code_permission_modes
    platform: Anthropic
    topic_keywords: "permission modes, acceptEdits, plan mode, auto mode, bypassPermissions, protected paths, .claude folder, claude -p denials"
    source_url: https://code.claude.com/docs/en/permission-modes
    runtime_strategy: platform_cached

provenance:
  sources:
    - source_docs/_refresh_log.json (sources keys + fetch_status + size context for all 104 cached docs)
    - update_agents/doc_refresh_agent.md frontmatter → primary_data.sources[] (platform, label, source_url, section_focus)
  last_reviewed: 2026-05-13

metadata:
  facts_count: 104
  platforms: [Anthropic, Google Gemini, Google ADK, OpenAI, xAI]
  platform_breakdown:
    Amazon: 5
    Anthropic: 23
    Google ADK: 19
    Google Gemini: 13
    "Microsoft/GitHub": 8
    Nous Research: 1
    Open standards: 7
    OpenAI: 15
    xAI: 13
---

# Source Docs Index

> Reference. Lookup table of the 104 cached platform documentation files in `source_docs/` — keyed by short_name, with platform, topic keywords, and source URL.

**Scope**: Catalogs every doc currently cached in `source_docs/*.md` so consumers (`doc_analysis_agent`, `merge_agent`, future agents) can resolve a short_name to its platform / topic / URL without grepping the cache or re-reading `_refresh_log.json` and `doc_refresh_agent.md` frontmatter together. Bounds OUT: live-doc fetching (that's `doc_refresh_agent`), proposal generation (that's `doc_analysis_agent`), and any per-doc body content (the cached `.md` files themselves remain the body authority).

**Provenance**: See YAML frontmatter → `provenance` block.

_Last updated: 2026-05-13_

## Audience

- **`doc_analysis_agent`** — looks up a short_name to know which platform's doc it just diffed, which gives it the convergence-platform tag in proposal scoring.
- **`merge_agent`** — looks up a short_name to know the canonical `platform` / `label` / `source_url` for the front matter when promoting a brand-new doc whose target file does not yet exist.
- **Future agents** that need platform-specific doc routing (e.g., "find the Anthropic citation primitive doc" → resolve to `anthropic_citations`).

## Out of Scope

- The doc body itself — read the cached `.md` directly when content is needed.
- Per-doc freshness — that lives in `source_docs/_refresh_log.json` (the canonical refresh log; this index is intentionally derivative and may lag).
- Fetch configuration (URLs to try, suspect-overwrite threshold, retry logic) — that's `doc_refresh_agent.md` frontmatter.

## Related Knowledge

- `knowledge/behavioral-discipline.md` — the universal discipline (YAML frontmatter + narrative); consumed by every agent including the ones that read this index.

## Entries

The 104 entries are enumerated in YAML frontmatter → `facts[]`. Each entry carries: `short_name`, `platform`, `topic_keywords`, `source_url`, `runtime_strategy` (`platform_cached` for all 104, since each is already cached locally in `source_docs/`).

Below is a per-platform summary for human scanning; the authoritative list is in the frontmatter.

### Open standards (7 docs)

- `agents_md_standard`: AGENTS.md open format, nested files, precedence, tool support
- `agentskills_overview`: open Agent Skills standard, adopters, progressive disclosure
- `agentskills_specification`: SKILL.md format, frontmatter fields, scripts/references/assets, validation
- `agent_plugins_overview`: open Agent Plugins format, package layout, steering committee
- `agent_plugins_specification`: Agent Plugins 1.1.0 spec: manifest, skills, mcp.json, hooks.json, extensions, conformance
- `agent_plugins_build`: building a minimal Agent Plugin, adding components
- `agent_plugins_clients`: clients that load Agent Plugins and which components each supports

### Anthropic (23 docs)

- `anthropic_advisor_tool`: executor + advisor model pairing, tool parameters, billing, best practices
- `anthropic_agent_sdk`: agent SDK, agent loop, subagents, sessions, hooks, compaction, permissions
- `anthropic_agents`: agent skills, progressive disclosure, skill authoring, enterprise governance, API integration (this is the Agent Skills overview)
- `anthropic_citations`: document content block, citations.enabled, cited_text, char/page/block indices, streaming citations_delta, incompatible with structured outputs
- `anthropic_files`: Files API beta (anthropic-beta files-api-2025-04-14), file_id in document/image blocks, 500MB/file 500GB/org, MIME types
- `anthropic_managed_agents_multi_agent`: subagent delegation, dynamic workflows, session advisor, move from the coordinator type
- `anthropic_managed_agents_overview`: Managed Agents core concepts, when to use, beta access
- `anthropic_managed_agents_quickstart`: first Managed Agents session, SDK install, complete app
- `anthropic_managed_agents_tools`: built-in toolset, toolset configuration, custom tools
- `anthropic_prompt_caching`: cache_control ephemeral, 5m/1h TTLs, tools/system/messages prefix ordering, 4 breakpoints, pre-warming
- `anthropic_skills_best_practices`: skill authoring principles, structure, descriptions, examples
- `anthropic_skills_enterprise`: skill security review, evaluation, lifecycle, organizing and versioning at scale
- `anthropic_skills_quickstart`: using prebuilt Skills through the API, file download
- `anthropic_subagents`: AgentDefinition fields, parent_tool_use_id tracking, subagent invocation, stateless context, subagent resumption
- `anthropic_tool_use`: tool_choice, fallback handling, strict mode, parallel tool use, tool runner, MCP tools
- `claude_code_features_overview`: choosing between CLAUDE.md, skills, subagents, hooks, MCP and plugins; context costs
- `claude_code_hooks`: hook events, configuration, input/output reference
- `claude_code_hooks_guide`: first hook, automation examples, prompt-based and agent-based hooks
- `claude_code_memory`: CLAUDE.md files, rules, AGENTS.md handling, auto memory
- `claude_code_plugins`: what a plugin is, marketplaces, install scopes
- `claude_code_skills`: skill locations, configuration, arguments, bundled skills, advanced patterns
- `claude_code_subagents`: custom subagents, configuration, forks, examples
- `claude_code_permission_modes`: permission modes, acceptEdits, plan mode, auto mode, bypassPermissions, protected paths, .claude folder, claude -p denials

### Google ADK (19 docs)

- `google_adk_2_0_overview`: ADK 2.0 hub: graph, dynamic and collaborative workflows, language guides
- `google_adk_2_0_python`: ADK Python 2.0 release, 1.x compatibility
- `google_adk_a2a`: Agent2Agent protocol hub page, 7 child page links (navigation only)
- `google_adk_a2a_extension`: ADK extension to A2A state propagation, artifact transfer, ADK metadata in AgentCard
- `google_adk_a2a_intro`: A2A protocol overview, AgentCard, Skills, Messages, Tasks, RemoteA2aAgent
- `google_adk_a2a_quickstart_consuming`: Consume remote A2A agent (Python) RemoteA2aAgent, AGENT_CARD_WELL_KNOWN_PATH, task lifecycle
- `google_adk_a2a_quickstart_consuming_go`: Consume remote A2A agent (Go) — code samples
- `google_adk_a2a_quickstart_consuming_java`: Consume remote A2A agent (Java) — code samples
- `google_adk_a2a_quickstart_exposing`: Expose A2A agent (Python) AgentCard authoring, to_a2a wrapper, agent_executor, app_builder
- `google_adk_a2a_quickstart_exposing_go`: Expose A2A agent (Go) — code samples
- `google_adk_a2a_quickstart_exposing_java`: Expose A2A agent (Java) — code samples
- `google_adk_bigquery_analytics`: BigQuery Agent Analytics plugin, OpenTelemetry spans
- `google_adk_context`: InvocationContext, context types, callbacks and tools
- `google_adk_data_agents`: Google Cloud Data Agents toolset, authentication
- `google_adk_multi_agents`: workflows hub (the multi-agents page moved to /workflows/)
- `google_adk_sessions`: Session objects, SessionService implementations, lifecycle
- `google_adk_skills`: skills in ADK agents, structure, sources, validation
- `google_adk_streaming`: live and voice agents (the streaming page moved to /live/)
- `google_adk_tools_integrations`: catalog of ADK tools and integrations

### Google Gemini (13 docs)

- `google_agents_overview`: Gemini managed agents, security, pricing, limits, frameworks
- `google_antigravity_agent`: Antigravity agent capabilities, tools, function calling, MCP
- `google_caching`: cachedContent, implicit vs explicit caching, TTL/expire_time, min 1024 (Flash) / 4096 (Pro) tokens
- `google_coding_agents`: Gemini agent skills, docs MCP server, plugin, AGENTS.md rules
- `google_deep_research_agent`: Deep Research agent, background runs, collaborative planning
- `google_files`: client.files.upload, file URI references, 48hr persistence, 50MB PDF / 2GB other, 20GB/project, >100MB threshold
- `google_gemini_agentic`: function calling, parallel/compositional calling, thinking models, MCP, Google Search built-in tool
- `google_gemini_cli_skills`: Agent Skills in Gemini CLI, discovery tiers, managing skills
- `google_gems_overview`: Gem creation, 4 pillars (persona/task/context/format), knowledge files, system instructions, sharing
- `google_interactions_api`: Interactions API, chained turns, supported models and agents
- `google_managed_agents`: custom managed agents, environments, invocation overrides
- `google_structured_output`: response_mime_type, response_json_schema, JSON schema features, structured output vs function calling
- `google_system_instructions`: system instruction patterns, persona/task/context/format, best practices, Gemini 3 template

### Nous Research (1 docs)

- `nous_hermes_agent`: Hermes Agent, learning loop, self-created skills

### OpenAI (15 docs)

- `openai_agents_class`: Agent class, Agent.as_tool() (delegate_to_* peer), tool_use_behavior, dynamic instructions, output_type
- `openai_agents_sdk`: agents, handoffs, guardrails, lifecycle hooks, tool_choice, structured output, MCP, multi-agent patterns
- `openai_codex_agents_md`: how Codex discovers and layers AGENTS.md, fallback filenames
- `openai_codex_skills`: building skills for ChatGPT and Codex, load locations, distribution, metadata
- `openai_file_search`: file_search Responses API tool, vector_store_ids, max_num_results, include=file_search_call.results, metadata filters, 22+ formats
- `openai_handoffs`: Handoff object, tool_name_override (transfer_to_<agent_name>), on_handoff, input_filter, HandoffInputData, RECOMMENDED_PROMPT_PREFIX
- `openai_mcp`: MCP integration choices, hosted, HTTP and stdio servers
- `openai_models`: model setup, non-OpenAI providers, mixing models, retries
- `openai_multi_agent`: Agents-as-tools vs Handoffs decision matrix, LLM-orchestrated vs code-orchestrated, manager-style
- `openai_running_agents`: Runner.run/run_sync/run_streamed, max_turns/MaxTurnsExceeded, RunConfig, 4 persistence strategies, exception hierarchy
- `openai_sandbox_agents`: sandbox agent quickstart
- `openai_sandbox_guide`: SandboxAgent options, sandbox clients, memory, composition
- `openai_tracing`: Trace/Span, agent_span, handoff_span, parent_id (peer of Anthropic parent_tool_use_id), sensitive-data controls, 30+ integrations
- `openai_codex_hooks`: Codex hooks, PreToolUse, hooks.json, hook trust, blocking commands
- `openai_codex_subagents`: codex, subagents, custom agents, agent configuration, toml, parallel

### xAI (13 docs)

- `xai_collections`: collections_search tool (RAG), citation URI collections://<collection_id>/files/<file_id>, peer of OpenAI file_search
- `xai_files`: chat with files, public URLs and file IDs, streaming
- `xai_grok_build`: Grok Build terminal UI, install, headless runs
- `xai_grok_multi_agent_model_card`: Grok 4.20 multi-agent model card 2M context, pricing $1.25/$0.20/$2.50 per 1M, 1800 RPM, 10M TPM, us-east-1 + eu-west-1, 6 aliases
- `xai_grok_skills`: Grok Build skills, directories, SKILL.md format, file scoping, invocation control
- `xai_imagine`: image and video generation and editing
- `xai_multi_agent`: agent_count=4 or 16, grok-4.20-multi-agent, leader-agent synthesis, use_encrypted_content, built-in-tools-only, Chat Completions incompatible
- `xai_overview`: 4 APIs (Responses/Voice/Imagine Images+Video), grok-4.3, OpenAI-compat client, base URL https://api.x.ai/v1
- `xai_speech_to_text`: speech-to-text API, streaming, redaction
- `xai_text_to_speech`: text-to-speech API, voices, speech tags
- `xai_voice_agent`: speech-to-speech API, events, sessions, tools
- `xai_grok_agents_window_plugins`: Grok Build (formerly Cursor) plugins, marketplace, components
- `xai_grok_agents_window_rules`: Grok Build (formerly Cursor) project rules, AGENTS.md

### Microsoft/GitHub (8 docs)

- `github_copilot_agent_skills`: Copilot agent skills, where they work, sources of shared skills
- `github_copilot_plugins`: Copilot plugins, what they bundle, installing and sharing
- `github_copilot_custom_instructions`: Copilot custom instruction types, AGENTS.md, precedence
- `github_copilot_repo_instructions`: repository-wide and path-specific instructions, AGENTS.md support
- `vscode_agent_skills`: VS Code agent skills, locations, SKILL.md format, invocation
- `vscode_agent_plugins`: VS Code agent plugins, plugin formats, marketplaces, workspace recommendations
- `vscode_custom_instructions`: VS Code instruction files, AGENTS.md, CLAUDE.md, scope
- `vscode_hooks`: VS Code agent hooks, events, configuration

### Amazon (5 docs)

- `kiro_skills`: Kiro agent skills, locations, format
- `kiro_powers`: Kiro powers: bundled MCP, steering and hooks
- `kiro_steering`: Kiro steering files, inclusion modes, AGENTS.md
- `kiro_hooks`: Kiro agent hooks, triggers and actions
- `kiro_custom_agents`: Kiro custom agents and subagents

Total: **104 docs**.

## Why this is `read_at_runtime`

With 104 entries each carrying short_name + platform + topic keywords + URL + runtime_strategy, the frontmatter body comfortably exceeds the 8000-token embed threshold. Consumers should retrieve this file at runtime rather than embed it in the system prompt of every call. See `runtime_strategy` in the YAML frontmatter.
