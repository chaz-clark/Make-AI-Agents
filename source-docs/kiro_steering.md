---
platform: Amazon
label: kiro_steering
source_url: https://kiro.dev/docs/steering
last_fetched: 2026-12-21
fetch_status: success
notes: ""
---

> ## Documentation Index
> Fetch the complete documentation index at: https://kiro.dev/llms.txt
> Use this file to discover all available pages before exploring further.

# Steering

> Guide Kiro's AI with persistent context through markdown documents that define your standards, architecture, and conventions

Last updated: 2026-12-15 (UTC; Based on last git commit)

## What is steering?

Steering gives Kiro persistent knowledge about your project through markdown files. Instead of explaining your conventions in every chat, steering files ensure Kiro consistently follows your established patterns, libraries, and standards.

| Capability                                                                                    |   IDE  |            CLI           | Web | Mobile |
| --------------------------------------------------------------------------------------------- | :----: | :----------------------: | :-: | :----: |
| Workspace steering (`.kiro/steering/`)                                                        |    ✓   |             ✓            |  ✓  |    ✓   |
| Global steering (`~/.kiro/steering/`)                                                         |    ✓   |             ✓            |  —  |    —   |
| Upload local steering to [cloud configuration](https://kiro.dev/docs/web/cloud-configuration.md) | Opt-in |          Opt-in          |  ✓  |    —   |
| Generate foundation files via UI                                                              |    ✓   |             —            |  —  |    —   |
| Inclusion modes                                                                               |    ✓   | V3: full; V1/V2: partial |  ✓  |    ✓   |
| AGENTS.md support                                                                             |    ✓   |             ✓            |  ✓  |    ✓   |

On Web, "Global steering" refers to your local `~/.kiro/steering/` directory, which the cloud sandbox cannot read. To reuse personal steering across cloud sessions, upload it through [Configuration Sync](https://kiro.dev/docs/web/cloud-configuration.md); the cloud copy then applies to every cloud session.

## Key benefits

**Consistent Code Generation** - Every component, API endpoint, or test follows your team's established patterns and conventions.

**Reduced Repetition** - No need to explain project standards in each conversation. Kiro remembers your preferences.

**Team Alignment** - All developers work with the same standards, whether they're new to the project or seasoned contributors.

**Scalable Project Knowledge** - Documentation that grows with your codebase, capturing decisions and patterns as your project evolves.

## Steering file scope

Steering files can be created with a workspace scope or a global scope.

### Workspace steering

Workspace steering files reside in your project root folder under `.kiro/steering/`, and apply only to that specific workspace. Workspace steering files can be used to inform Kiro of patterns, libraries, and standards that apply to an individual workspace.

### Global steering

Global steering files reside in your home directory under `~/.kiro/steering/`, and apply to all workspaces. Global steering files can be used to inform Kiro of conventions that apply to _all_ your workspaces.

In case of conflicting instructions between global and workspace steering, Kiro will prioritize the workspace steering instructions. This allows you to specify global directives that generally apply to all your workspaces, while preserving the ability to override those directives for specific workspaces.

### Team steering

The global steering feature can be used to define centralized steering files that apply to entire teams. Team steering files can be pushed to user's PCs via MDM solutions or Group Policies, or downloaded by users to their PCs from a central repository, and placed into the `~/.kiro/steering` folder.

## Project steering files

Kiro provides project steering files to establish core project context:

**Product Overview** (`product.md`) - Defines your product's purpose, target users, key features, and business objectives. This helps Kiro understand the "why" behind technical decisions and suggest solutions aligned with your product goals.

**Technology Stack** (`tech.md`) - Documents your chosen frameworks, libraries, development tools, and technical constraints. When Kiro suggests implementations, it will prefer your established stack over alternatives.

**Project Structure** (`structure.md`) - Outlines file organization, naming conventions, import patterns, and architectural decisions. This helps generated code fit your existing codebase.

These foundation files are included in every interaction by default, forming the baseline of Kiro's project understanding.

**IDE**

To generate project steering files in the IDE:

1. Navigate to the **Steering** section in the Kiro panel
2. Click the **Generate Steering Docs** button, or click the **+** button and select the **Foundation steering files** option
3. Kiro will create three project steering files in `.kiro/steering/`

**CLI**

To create project steering files in the CLI:

1. Create a `.kiro/steering/` folder in your project root for workspace scope or `~/.kiro/steering/` folder for global scope
2. Add markdown files (`product.md`, `tech.md`, `structure.md`) with your project standards
3. Kiro will automatically load these files in chat sessions

**Web**

The agent automatically looks for steering files in the `.kiro/steering/` folder at the root of your repository. Create or edit project steering markdown files there, and the agent picks them up in every session.

To use personal steering in cloud sessions without committing it to the repository, upload it from **Agent Config > Cloud Config** in [Kiro Web](https://app.kiro.dev/settings/cloud-config), then create or edit the cloud copy under **Agent Config > Steering**. Cloud steering applies across all your cloud sessions.

## Creating custom steering files

Extend Kiro's understanding with specialized guidance tailored to your project's unique needs.

**IDE**

1. Navigate to the **Steering** section in the Kiro panel
2. Click the **+** button
3. Select the scope of the steering file: workspace or global
4. Choose a descriptive filename (e.g., `api-standards.md`)
5. Write your guidance using standard markdown syntax
6. Use natural language to describe your requirements

Once created, steering files become immediately available across all Kiro interactions.

**CLI**

1. Create a new `.md` file in `.kiro/steering/` (workspace scope) or `~/.kiro/steering/` (global scope)
2. Choose a descriptive filename (e.g., `api-standards.md`)
3. Write your guidance using standard markdown syntax
4. Use natural language to describe your requirements

Custom steering files become immediately available across all Kiro CLI chat sessions.

**Web**

For project steering:

1. Add a new `.md` file to the `.kiro/steering/` folder in your repository
2. Choose a descriptive filename (e.g., `api-standards.md`)
3. Write your guidance using standard markdown syntax

For personal steering used by cloud sessions, upload files from **Agent Config > Cloud Config** in [Kiro Web](https://app.kiro.dev/settings/cloud-config), then create or edit them under **Agent Config > Steering**.

The agent picks up new steering files automatically in subsequent sessions.

## Steering with custom agents

When using [custom agents](https://kiro.dev/docs/custom-agents/creating.md), steering files are not automatically included. You must explicitly add them to the agent's `resources` configuration to load steering context.

To include all steering files in a custom agent, add the following to your agent configuration:

```json
{
  "resources": ["file://.kiro/steering/**/*.md"]
}
```

This glob pattern ensures all markdown files in your steering directory are loaded when using the agent. See the [custom agents documentation](https://kiro.dev/docs/custom-agents/creating.md) for a complete configuration example.

## Agents.md

Kiro supports providing steering directives via the [AGENTS.md](https://agents.md/) standard. AGENTS.md files are in markdown format, similar to Kiro steering files; however, AGENTS.md files do not support [inclusion modes](#inclusion-modes) and are always included.

You can add AGENTS.md files to the global steering file location (`~/.kiro/steering/`), or to the root folder of your workspace, and they will get picked up by Kiro automatically.

AGENTS.md files are also discovered in subdirectories throughout your workspace. This lets you place an AGENTS.md next to the code it describes — for example, one in `services/api/` and another in `packages/ui/` — and each is loaded as steering context alongside your other steering files.

## Inclusion modes

Steering files can be configured to load at different times based on your needs. This flexibility helps optimize performance and ensures relevant context is available when needed.

Configure inclusion modes by adding front matter to the top of your steering files. The front matter uses YAML syntax and must be placed at the very beginning of the file, enclosed by triple dashes (`---`).

> **ℹ️ Info:** The inclusion configuration must be the first content in the file - no blank lines or content before it.

### Always included (default)

```yaml
---
inclusion: always
---
```

These files are loaded into every Kiro interaction automatically. Use this mode for core standards that should influence all code generation and suggestions. Examples include your technology stack, coding conventions, and fundamental architectural principles.

**Best for**: Workspace-wide standards, technology preferences, security policies, and coding conventions that apply universally.

Always-included files use context in every interaction, so keep them short. In the IDE, the context usage indicator in the chat input warns you when one always-included file you wrote is over 40,000 characters, or when your always-included files together are over 100,000 characters. Hover over the indicator to open **Context Usage** and see the **Large always-included steering** warning. To clear it, shorten the files, or switch them to [auto inclusion](#auto-inclusion) and add a description. To hide these warnings in the IDE, turn off the `kiroAgent.steering.sizeWarnings` setting; open chats pick up the change when you reopen them. Only steering files you write count toward these limits. Steering from Powers, MCP servers, and your organization does not count. In the CLI, a V3 session warns about the same limits above the prompt and in `/context show`; see [Viewing context usage](https://kiro.dev/docs/cli/chat/context.md#viewing-context-usage).

### Conditional inclusion

```yaml
---
inclusion: fileMatch
fileMatchPattern: "components/**/*.tsx"
---
```

Files are automatically included only when working with files that match the specified pattern. This keeps context relevant and reduces noise by loading specialized guidance only when needed.

You can also specify multiple patterns using an array:

```yaml
---
inclusion: fileMatch
fileMatchPattern: ["**/*.ts", "**/*.tsx", "**/tsconfig.*.json"]
---
```

**Common patterns**:

- `"*.tsx"` - React components and JSX files
- `"app/api/**/*"` - API routes and backend logic
- `"**/*.test.*"` - Test files and testing utilities
- `"src/components/**/*"` - Component-specific guidelines
- `"*.md"` - Documentation files
- `["**/*.ts", "**/*.tsx"]` - All TypeScript files
- `["*.js", "*.jsx", "*.ts", "*.tsx"]` - All JavaScript and TypeScript files

**Best for**: Domain-specific standards like component patterns, API design rules, testing approaches, or deployment procedures that only apply to certain file types.

### Manual inclusion

```yaml
---
inclusion: manual
---
```

Files are available on-demand by referencing them with `#steering-file-name` in your chat messages. This gives you precise control over when specialized context is needed without cluttering every interaction.

**Usage**: Type `#troubleshooting-guide` or `#performance-optimization` in chat to include that steering file for the current conversation. Manual steering files also appear as slash commands - type `/` in chat to see and select them.

**Best for**: Specialized workflows, troubleshooting guides, migration procedures, or context-heavy documentation that's only needed occasionally.

### Auto inclusion

```yaml
---
inclusion: auto
name: api-design
description: REST API design patterns and conventions. Use when creating or modifying API endpoints.
---
```

Files are automatically included when your request matches the description. This works similarly to [skills](https://kiro.dev/docs/skills.md) - Kiro uses the description to decide when the steering file is relevant.

| Field         | Required | Description                                                         |
| ------------- | -------- | ------------------------------------------------------------------- |
| `name`        | Yes      | Identifier for the steering file. Used for display and matching.    |
| `description` | Yes      | When to include this file. Kiro matches this against your requests. |

Auto-inclusion steering files also appear as slash commands in chat. Type `/` followed by the steering file name to explicitly include it, in addition to the automatic activation based on description matching.

**Best for**: Context-heavy guidance that should only load when relevant - like specialized domain knowledge, complex workflows, or detailed reference material that would overwhelm always-on steering.

> **ℹ️ Info:** Kiro CLI V3 supports all four inclusion modes: `always`, `fileMatch`, `manual`, and `auto`. In V1/V2, files marked `always` load automatically. Files marked `fileMatch` or `manual` are excluded from automatic loading, and those engines do not provide V3's complete matching and activation behavior.

## File references

Link to live workspace files to keep Steering current. Whole-file references work across surfaces:

```markdown
#[[file:<relative_file_name>]]
```

Kiro IDE and CLI V3 also support one line, an inclusive line range, or a one-level folder listing:

```markdown
# One line or an inclusive line range
#[[file:<relative_file_name>:<line>]]
#[[file:<relative_file_name>:<start>-<end>]]

# One-level folder listing
#[[folder:<relative_folder_name>]]
```

Examples:

- API specs on any surface: `#[[file:api/openapi.yaml]]`
- Selected rules: `#[[file:docs/api-guidelines.md:12-28]]`
- Component patterns on any surface: `#[[file:components/ui/button.tsx]]`
- Config directory: `#[[folder:config]]`

On these surfaces, relative paths resolve from the workspace root for workspace Steering, from `~/.kiro/steering/` for global Steering, and from the containing folder for an `AGENTS.md` file. References follow the session's file-read permissions and ignore rules. If a reference cannot be resolved, Kiro leaves a visible unresolved-reference marker in the Steering content instead of silently dropping the document.

## Steering during a session

In addition to persistent steering files, you can steer Kiro in real time during any session by providing direction in the chat:

- "Use the repository's existing error handling pattern"
- "Follow the same approach as the UserService class"
- "Make sure to add integration tests, not just unit tests"

> **ℹ️ Info:** On Kiro Web, you can steer autonomous-mode tasks the same way — direction you give during the task acts as steering for it.

## Teaching through code reviews

On Kiro Web, you can steer the agent by leaving feedback on pull requests. When you comment on a PR with guidance like "always use our standard error handling" or "follow our naming conventions," the agent learns and applies those patterns to future work across all your repositories.

Only your feedback (the user who created the task) influences the agent's learnings. Other reviewers' comments don't affect what the agent learns.

## Best practices

**Keep Files Focused** - One domain per file - API design, testing, or deployment procedures.

**Use Clear Names**:

- `api-rest-conventions.md` - REST API standards
- `testing-unit-patterns.md` - Unit testing approaches
- `components-form-validation.md` - Form component standards

**Include Context** - Explain why decisions were made, not just what the standards are.

**Provide Examples** - Use code snippets and before/after comparisons to demonstrate standards.

**Security First** - Never include API keys, passwords, or sensitive data. Steering files are part of your codebase.

**Maintain Regularly**:

- Review during sprint planning and architecture changes
- Test file references after restructuring
- Treat steering changes like code changes - require reviews

## Common steering file strategies

**API Standards** (`api-standards.md`) - Define REST conventions, error response formats, authentication flows, and versioning strategies. Include endpoint naming patterns, HTTP status code usage, and request/response examples.

**Testing Approach** (`testing-standards.md`) - Establish unit test patterns, integration test strategies, mocking approaches, and coverage expectations. Document preferred testing libraries, assertion styles, and test file organization.

**Code Style** (`code-conventions.md`) - Specify naming patterns, file organization, import ordering, and architectural decisions. Include examples of preferred code structures, component patterns, and anti-patterns to avoid.

**Security Guidelines** (`security-policies.md`) - Document authentication requirements, data validation rules, input sanitization standards, and vulnerability prevention measures. Include secure coding practices specific to your application.

**Deployment Process** (`deployment-workflow.md`) - Outline build procedures, environment configurations, deployment steps, and rollback strategies. Include CI/CD pipeline details and environment-specific requirements.

## Related documentation

- [Skills](https://kiro.dev/docs/skills.md) - On-demand modular instruction packages for specialized workflows
- [Hooks](https://kiro.dev/docs/hooks.md) - Automate agent actions based on events
- [Custom Agents](https://kiro.dev/docs/custom-agents.md) - Build specialized agents with tailored steering
