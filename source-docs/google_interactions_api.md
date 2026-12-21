---
platform: Google Gemini
label: google_interactions_api
source_url: https://aistudio.google.com/docs/interactions-overview
last_fetched: 2026-12-20
fetch_status: success
notes: ""
---

> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Interactions API

The Interactions API is our new interface and the most straightforward way to
build with Gemini models and agents. As of June 2026, it is Generally Available
and the recommended interface for all new projects.

While it is now considered legacy, the original
[`generateContent`](/docs/text-generation?generate-content=true) API remains fully
supported.

## Why use the Interactions API? {#why-interactions}

*   **New capabilities out of the box**: Optional server-side conversation state
    using `previous_interaction_id`, observable execution steps for debugging
    and UI rendering, and background execution for long-running tasks using
    `background=true`.

*   **Lower cost with higher cache hit rates**: Server-side state management
    enables more efficient context caching across turns, reducing token costs
    for multi-turn conversations.

*   **Built for frontier models and agents**: Purpose-built for thinking models,
    multi-step tool use, and complex reasoning flows — simplifying the process
    of building, debugging, and orchestrating agentic applications.

*   **Single API for models and agents**: One unified interface for calling
    Gemini models and agents directly such as Deep Research and custom managed
    agents — no separate endpoints or patterns to learn.

*   **Where new things launch**: Going forward, new models and capabilities
    beyond the core mainline family, along with new agentic capabilities and
    tools, will launch on the Interactions API.


By default, the Interactions API stores requests so you can leverage the
server-side state management features by using `previous_interaction_id`. You
can opt into stateless behavior by setting `store=false`. See the [data
retention](/docs/interactions-overview#data-storage-retention) section for
details.

## Get started {#get-started}

*   **Set up your coding agent**: Connect to the **Gemini Docs MCP** and install
    the `gemini-api-dev` skill to give your assistant direct access to the
    latest developer docs and best practices. [Set up your coding agent
    →](/docs/coding-agents)

*   **Migrate from `generateContent`**: If you have an existing integration,
    follow the [Migration Guide](/docs/migrate-to-interactions) to transition to
    the Interactions API.

*   **Get started**: Get started in the [Interactions API Get started
    guide](/docs/get-started).

*   **Use the CLI**: Run the Interactions API from your terminal, shell
    scripts, or coding agent subprocesses with the
    [Gemini API CLI](/docs/cli) (`gemini-api`).


### Feature Guides {#feature-guides}

Explore the specific capabilities of the Interactions API through these guides.
You can use the toggle on these pages to switch between generateContent and
Interactions API:

*   [Text generation](/docs/text-generation)
*   [Image generation](/docs/image-generation)
*   [Image understanding](/docs/image-understanding)
*   [Audio understanding](/docs/audio)
*   [Live Interactions API (WebRTC and WebSocket)](/docs/live-api/live-interactions)
*   [Full-duplex audio and video (Gemini Live Duplex 1)](/docs/live-api/duplex)
*   [Video understanding](/docs/video-understanding)
*   [Document processing](/docs/document-processing)
*   [Function calling](/docs/function-calling)
*   [Structured output](/docs/structured-output)
*   [Deep Research agent](/docs/deep-research)
*   [Flex inference](/docs/flex-inference)
*   [Priority inference](/docs/priority-inference)

## How the Interactions API works {#how-it-works}

The Interactions API centers around a core resource: the
[**`Interaction`**](/api-reference/interactions-api#Resource:Interaction).
An `Interaction` represents a complete turn in a conversation or task. It acts
as a session record, containing the entire history of an interaction as a
chronological sequence of **execution steps**. These steps include model
thoughts, server-side or client-side tool calls and results (like
`function_call` and `function_result`), and the final `model_output`. The stored
resource (retrieved via `interactions.get`) also includes `user_input` steps for
full context, though the `interactions.create` response only returns
model-generated steps.

When you make a call to
[`interactions.create`](/api-reference/interactions-api/create-interaction),
you are creating a new `Interaction` resource:

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Tell me a short story about a time-traveling lighthouse."
)

print(interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI();

const interaction = await client.interactions.create({
  model: "gemini-helium",
  input: "Tell me a short story about a time-traveling lighthouse.",
});

console.log(interaction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.Content;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ModelOutputStep;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Collections;

Client client = new Client();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-helium"))
        .input(InteractionsInput.of("Tell me a short story about a time-traveling lighthouse."))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

for (Step step : interaction.steps().orElse(Collections.emptyList())) {
  if (step instanceof ModelOutputStep outputStep) {
    for (Content contentBlock : outputStep.content().orElse(Collections.emptyList())) {
      if (contentBlock instanceof TextContent textContent) {
        System.out.println(textContent.text().orElse(""));
      }
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    res, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-helium"),
            Input: genai.Ptr(interactions.NewInteractionsInput("Tell me a short story about a time-traveling lighthouse.")),
        }),
    })
    if err != nil {
        log.Fatal(err)
    }
    for _, step := range res.Interaction.Steps {
        if step.ModelOutputStep != nil {
            for _, block := range step.ModelOutputStep.Content {
                if block.TextContent != nil {
                    fmt.Println(block.TextContent.Text)
                }
            }
        }
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("Tell me a short story about a time-traveling lighthouse."),
});

Console.WriteLine(response.Interaction?.OutputText);
```

REST

```bash
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "model": "gemini-helium",
    "input": "Tell me a short story about a time-traveling lighthouse."
  }'
```

CLI

```bash
gemini-api generate "Tell me a short story about a time-traveling lighthouse."
```

### Server-side state management {#server-side-state}

You can use the `id` of a completed interaction in a subsequent call using the
`previous_interaction_id` parameter to continue the conversation. The server
uses this ID to retrieve the conversation history, saving you from having to
resend the entire chat history:

Python

```python
from google import genai

client = genai.Client()

# 1. First turn
turn1 = client.interactions.create(
    model="gemini-helium",
    input="Hi, my name is Phil."
)

# 2. Second turn (chained using previous_interaction_id)
turn2 = client.interactions.create(
    model="gemini-helium",
    input="What is my name?",
    previous_interaction_id=turn1.id
)

print(turn2.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI();

// 1. First turn
const turn1 = await client.interactions.create({
  model: "gemini-helium",
  input: "Hi, my name is Phil.",
});

// 2. Second turn (chained using previous_interaction_id)
const turn2 = await client.interactions.create({
  model: "gemini-helium",
  input: "What is my name?",
  previous_interaction_id: turn1.id,
});

console.log(turn2.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.Content;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.ModelOutputStep;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.interactions.TextContent;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Collections;

Client client = new Client();

// 1. First turn
Interaction turn1 =
    client
        .interactions
        .create(
            CreateInteractionRequestBody.of(
                CreateModelInteraction.builder()
                    .model(Model.of("gemini-helium"))
                    .input(InteractionsInput.of("Hi, my name is Phil."))
                    .build()))
        .interaction()
        .get();

// 2. Second turn (chained using previousInteractionId)
Interaction turn2 =
    client
        .interactions
        .create(
            CreateInteractionRequestBody.of(
                CreateModelInteraction.builder()
                    .model(Model.of("gemini-helium"))
                    .input(InteractionsInput.of("What is my name?"))
                    .previousInteractionId(turn1.id().get())
                    .build()))
        .interaction()
        .get();

for (Step step : turn2.steps().orElse(Collections.emptyList())) {
  if (step instanceof ModelOutputStep outputStep) {
    for (Content contentBlock : outputStep.content().orElse(Collections.emptyList())) {
      if (contentBlock instanceof TextContent textContent) {
        System.out.println(textContent.text().orElse(""));
      }
    }
  }
}
```

Go

```go
package main

import (
    "context"
    "fmt"
    "log"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    // 1. First turn
    turn1, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model: interactions.Model("gemini-helium"),
            Input: genai.Ptr(interactions.NewInteractionsInput("Hi, my name is Phil.")),
        }),
    })
    if err != nil {
        log.Fatal(err)
    }

    // 2. Second turn (chained using PreviousInteractionID)
    turn2, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(interactions.CreateModelInteraction{
            Model:                 interactions.Model("gemini-helium"),
            Input:                 genai.Ptr(interactions.NewInteractionsInput("What is my name?")),
            PreviousInteractionID: turn1.Interaction.ID,
        }),
    })
    if err != nil {
        log.Fatal(err)
    }
    for _, step := range turn2.Interaction.Steps {
        if step.ModelOutputStep != nil {
            for _, block := range step.ModelOutputStep.Content {
                if block.TextContent != nil {
                    fmt.Println(block.TextContent.Text)
                }
            }
        }
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

// 1. First turn
var turn1 = (await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("Hi, my name is Phil."),
})).Interaction!;

// 2. Second turn (chained using PreviousInteractionId)
var turn2 = (await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("What is my name?"),
    PreviousInteractionId = turn1.Id,
})).Interaction!;

Console.WriteLine(turn2.OutputText);
```

REST

```bash
# Replace PREVIOUS_INTERACTION_ID with the id returned from the first turn
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "model": "gemini-helium",
    "input": "What is my name?",
    "previous_interaction_id": "PREVIOUS_INTERACTION_ID"
  }'
```

CLI

```bash
TURN1_ID=$(gemini-api generate "Hi, my name is Phil." --stream=false --jq '.id')
gemini-api generate "What is my name?" --previous-interaction-id "$TURN1_ID"
```

The `previous_interaction_id` parameter preserves only the conversation history
(inputs and outputs) using `previous_interaction_id`. The other parameters are
**interaction-scoped** and apply only to the specific interaction you are
currently generating:

-   `tools`
-   `system_instruction`
-   `generation_config` (including `thinking_level`, `temperature`, etc.)

This means you must re-specify these parameters in each new interaction if you
want them to apply. This server-side state management is optional; you can also
operate in stateless mode by sending the full conversation history in each
request.

### Data storage and retention {#data-storage-retention}

By default, the API stores all Interaction objects (`store=true`) in order to
simplify use of server-side state management features (with
`previous_interaction_id`), background execution (using `background=true`) and
observability purposes.

-   **Paid Tier**: The system retains interactions for **55 days**.
-   **Free Tier**: The system retains interactions for **1 day**.

If you don't want this, you can set `store=false` in your request. This control
is separate from state management; you can opt out of storage for any
interaction. However, note that `store=false` is incompatible with [background
execution](/docs/background-execution) and prevents using
`previous_interaction_id` for subsequent turns.

For Paid Tier projects, you can configure the retention window in [AI
Studio](https://aistudio.google.com/logs) to automatically mark logs for
deletion from project storage after 7, 14, 28, or 55 days. A shorter retention
may affect retrieval of past conversations.

You can delete stored interactions at any time using the [`delete`](/api-reference/interactions-api/delete-interaction) method programmatically, which
requires the interaction ID. You can also view and manage stored interactions
logs, including deletion from project storage, in [AI
Studio](https://aistudio.google.com/logs).

After the retention period expires, your data will be deleted automatically.

Interactions objects are processed according to the [terms](/docs/terms).

### View interactions in AI Studio {#viewing-interactions-in-ai-studio}

The API stores Interactions API requests executed with `store=true` for projects
on the Paid Tier. You can view them directly from the [Logs page in Google AI
Studio](https://aistudio.google.com/logs). See the [Logs
guide](/docs/logs-datasets) for more.

## Best practices {#best-practices}

*   **Cache hit rate**: Implicit caching is supported in both stateful and
    stateless modes (see
    [Quickstart](/docs/get-started#4-multi-turn-conversations)). Using
    `previous_interaction_id` (stateful) to continue conversations allows the
    system to more easily utilize implicit caching for the conversation history,
    which improves performance and reduces costs.
*   **Mixing interactions**: You have the flexibility to mix and match Agent and
    Model interactions within a conversation. For example, you can use a
    specialized agent, like the Deep Research agent, for initial data
    collection, and then use a standard Gemini model for follow-up tasks such as
    summarizing or reformatting, linking these steps with the
    `previous_interaction_id`. See [Pair models in multi-step
    workflows](/docs/choosing-a-model#pair-models) for modality compatibility
    when switching models across turns.

## Supported models & agents {#supported-models-agents}

| Model Name | Type | Model ID |
| :--- | :--- | :--- |
| Gemini Carbon | Model | `gemini-4-carbon` |
| Gemini Neon | Model | `gemini-4-neon` |
| Gemini Helium | Model | `gemini-helium` |
| Gemini Hydrogen | Model | `gemini-4-hydrogen` |
| Gemini 3.8 Flash | Model | `gemini-3.8-flash` |
| Gemini 3.6 Flash | Model | `gemini-3.6-flash` |
| Gemini 3.1 Pro Preview | Model | `gemini-3.1-pro-preview` |
| Gemini 3.5 Flash-Lite | Model | `gemini-3.5-flash-lite` |
| Gemini 3.1 Flash-Lite | Model | `gemini-3.1-flash-lite` |
| Gemini 3 Flash Preview | Model | `gemini-3-flash-preview` |
| Gemini 2.5 Flash-lite | Model | `gemini-2.5-flash-lite` |
| Gemini Nano Banana 3 | Model | `gemini-nano-banana-3` |
| Gemini Nano Banana 2.1 | Model | `gemini-nano-banana-2.1` |
| Gemini 3 Pro Image | Model | `gemini-3-pro-image` |
| Gemini 3.1 Flash Image | Model | `gemini-3.1-flash-image` |
| Gemini 3.1 Flash Lite Image | Model | `gemini-3.1-flash-lite-image` |
| Gemini 3.8 Flash TTS | Model | `gemini-3.8-flash-tts` |
| Gemini 3.8 Flash-Lite TTS | Model | `gemini-3.8-flash-lite-tts` |
| Gemini 3.1 Flash TTS Preview | Model | `gemini-3.1-flash-tts-preview` |
| Gemini Live 1 | Model (Live Interactions) | `gemini-live-1` |
| Gemini Live Duplex 1 | Model (Live Interactions) | `gemini-live-duplex-1` |
| Gemini Transcribe 1 | Model | `gemini-transcribe-1` |
| Gemini Omni 1.2 Flash | Model | `gemini-omni-1.2-flash` |
| Genie 4 | Model | `genie-4` |
| Gemma 4 31B IT | Model | `gemma-4-31b-it` |
| Gemma 4 26B MoE IT | Model | `gemma-4-26b-a4b-it` |
| Lyria 4 | Model | `lyria-4` |
| Lyria 3.5 | Model | `lyria-3.5` |
| Lyria 3 Clip Preview | Model | `lyria-3-clip-preview` |
| Lyria 3 Pro Preview | Model | `lyria-3-pro-preview` |
| Deep Research Preview | Agent | `deep-research-preview-04-2026` |
| Deep Research Max Preview | Agent | `deep-research-max-preview-04-2026` |
| Antigravity Preview | Agent | `antigravity-preview-09-2026` |

## SDKs {#sdk}

You can use latest version of the Google GenAI SDKs in order to access
Interactions API.

*   On Python, this is `google-genai` package from `2.3.0` version onwards.
*   On JavaScript, this is `@google/genai` package from `2.3.0` version onwards.
*   On Go, this is `google.golang.org/genai` package.
*   On Java, this is `com.google.genai:google-genai` package.

You can learn more about how to install the SDKs on [Libraries](/docs/libraries)
page.

## Limitations {#limitations}

The Interactions API does not yet support batch requests. Use the [Batch
API](/docs/batch-api) with the
[`generateContent`](/docs/text-generation?generate-content=true) API instead.

## Feedback {#feedback}

Your feedback is critical to the development of the Interactions API. Share your
thoughts, report bugs, or request features on our [Google AI Developer Community
Forum](https://discuss.ai.google.dev/c/gemini-api/4).

## What's next {#whats-next}

*   Try the [Interactions API quickstart
    notebook](https://colab.sandbox.google.com/github/google-gemini/cookbook/blob/main/quickstarts/Get_started_interactions_api.ipynb).
    *   Learn more about the [Gemini Deep Research agent](/docs/deep-research).

*   Use the [Gemini API CLI](/docs/cli) to call the API directly from your
    shell.
