---
platform: Google Gemini
label: google_gemini_agentic
source_url: https://aistudio.google.com/docs/function-calling
last_fetched: 2026-12-20
fetch_status: success
notes: ""
---

> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Function calling with the Gemini API

Function calling lets you connect models to external tools and APIs.
Instead of generating text responses, the model determines when to call specific
functions and provides the necessary parameters to execute real-world actions.
This allows the model to act as a bridge between natural language and real-world
actions and data. Function calling has 3 primary use cases:

- [**Take Actions:**](/docs/function-calling#meeting) Interact with external systems using APIs, such as
  scheduling appointments, creating invoices, sending emails, or controlling
  smart home devices.
- [**Augment Knowledge:**](/docs/function-calling#weather) Access information from external sources like
  databases, APIs, and knowledge bases.
- [**Extend Capabilities:**](/docs/function-calling#chart) Use external tools to perform computations and
  extend the limitations of the model, such as using a calculator or creating
  charts.

You can browse examples of these use cases below:

### Schedule Meeting {#meeting}

This example shows how to define a function that schedules a meeting with attendees at a specific time, allowing the model to parse user requests and return structured arguments to trigger actions in external systems.

Python

```python
from google import genai

schedule_meeting_function = {
    "type": "function",
    "name": "schedule_meeting",
    "description": "Schedules a meeting with specified attendees at a given time and date.",
    "parameters": {
        "type": "object",
        "properties": {
            "attendees": {"type": "array", "items": {"type": "string"}},
            "date": {"type": "string", "description": "Date (e.g., '2024-07-29')"},
            "time": {"type": "string", "description": "Time (e.g., '15:00')"},
            "topic": {"type": "string", "description": "The meeting topic."},
        },
        "required": ["attendees", "date", "time", "topic"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning.",
    tools=[{"type": "function", **schedule_meeting_function}],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: 'Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning.',
  tools: [
    {
      type: "function",
      name: "schedule_meeting",
      description: "Schedule a meeting with specified attendees, date, time, and topic.",
      parameters: {
        type: "object",
        properties: {
          attendees: {
            type: "array",
            items: { type: "string" },
            description: "List of attendee names or email addresses",
          },
          date: { type: "string", description: "Date of the meeting (YYYY-MM-DD)" },
          time: { type: "string", description: "Time of the meeting (HH:MM)" },
          topic: { type: "string", description: "Subject or topic of the meeting" },
        },
        required: ["attendees", "date", "time", "topic"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function to call: ${step.name}`);
    console.log(`Arguments: ${JSON.stringify(step.arguments)}`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning.",
    "tools": [{
        "type": "function",
        "name": "schedule_meeting",
        "description": "Schedules a meeting with specified attendees at a given time and date.",
        "parameters": {
          "type": "object",
          "properties": {
            "attendees": {"type": "array", "items": {"type": "string"}},
            "date": {"type": "string"},
            "time": {"type": "string"},
            "topic": {"type": "string"}
          },
          "required": ["attendees", "date", "time", "topic"]
        }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> attendeesProp = new HashMap<>();
attendeesProp.put("type", "array");
Map<String, Object> itemsMap = new HashMap<>(); itemsMap.put("type", "string"); attendeesProp.put("items", itemsMap);

Map<String, Object> dateProp = new HashMap<>();
dateProp.put("type", "string");
dateProp.put("description", "Date (e.g., \"2024-07-29\")");

Map<String, Object> timeProp = new HashMap<>();
timeProp.put("type", "string");
timeProp.put("description", "Time (e.g., \"15:00\")");

Map<String, Object> topicProp = new HashMap<>();
topicProp.put("type", "string");
topicProp.put("description", "The meeting topic.");

Map<String, Object> properties = new HashMap<>();
properties.put("attendees", attendeesProp);
properties.put("date", dateProp);
properties.put("time", timeProp);
properties.put("topic", topicProp);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("attendees", "date", "time", "topic"));

Function scheduleMeetingFunction =
    Function.builder()
        .name("schedule_meeting")
        .description("Schedules a meeting with specified attendees at a given time and date.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("Schedule a meeting with Bob and Alice for 03/27/2025 at 10:00 AM about Q3 planning."))
        .tools(Arrays.asList(scheduleMeetingFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println("Function to call: " + functionCall.name().orElse(""));
      System.out.println("Arguments: " + functionCall.arguments().orElse(null));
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

    scheduleMeetingFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("schedule_meeting"),
        Description: genai.Ptr("Schedules a meeting with specified attendees at a given time and date."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "attendees": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "string"},
                },
                "date": map[string]any{
                    "type":        "string",
                    "description": "Date (e.g., '2024-07-29')",
                },
                "time": map[string]any{
                    "type":        "string",
                    "description": "Time (e.g., '15:00')",
                },
                "topic": map[string]any{
                    "type":        "string",
                    "description": "The meeting topic.",
                },
            },
            "required": []string{"attendees", "date", "time", "topic"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning."),
                Tools: []interactions.Tool{scheduleMeetingFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var scheduleMeetingFunction = new Function
{
    Name = "schedule_meeting",
    Description = "Schedules a meeting with specified attendees at a given time and date.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["attendees"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "string" },
            },
            ["date"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "Date (e.g., '2024-07-29')",
            },
            ["time"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "Time (e.g., '15:00')",
            },
            ["topic"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The meeting topic.",
            },
        },
        ["required"] = new List<string> { "attendees", "date", "time", "topic" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr(
        "Schedule a meeting with Bob and Alice for 03/14/2025 at 10:00 AM about Q3 planning."),
    Tools = new List<Tool> { Tool.CreateFunction(scheduleMeetingFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

### Get Weather {#weather}

This example shows how to define a function that retrieves temperature data for a location, enabling the model to call external APIs to answer queries requiring real-time or external information.

Python

```python
from google import genai

weather_function = {
    "type": "function",
    "name": "get_current_temperature",
    "description": "Gets the current temperature for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "The city name, e.g. San Francisco",
            },
        },
        "required": ["location"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="What's the temperature in London?",
    tools=[weather_function],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: "What's the temperature in London?",
  tools: [
    {
      type: "function",
      name: "get_current_weather",
      description: "Get the current weather for a given location",
      parameters: {
        type: "object",
        properties: {
          location: { type: "string", description: "City and state, e.g. San Francisco, CA" },
          unit: { type: "string", enum: ["celsius", "fahrenheit"] },
        },
        required: ["location"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function to call: ${step.name}`);
    console.log(`Arguments: ${JSON.stringify(step.arguments)}`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "What'\''s the temperature in London?",
    "tools": [{
      "type": "function",
      "name": "get_current_temperature",
      "description": "Gets the current temperature for a given location.",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {"type": "string", "description": "The city name"}
        },
        "required": ["location"]
      }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> locationProp = new HashMap<>();
locationProp.put("type", "string");
locationProp.put("description", "The city name, e.g. San Francisco");

Map<String, Object> properties = new HashMap<>();
properties.put("location", locationProp);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("location"));

Function weatherFunction =
    Function.builder()
        .name("get_current_temperature")
        .description("Gets the current temperature for a given location.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("What's the temperature in London?"))
        .tools(Arrays.asList(weatherFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println("Function to call: " + functionCall.name().orElse(""));
      System.out.println("Arguments: " + functionCall.arguments().orElse(null));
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

    weatherFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_current_temperature"),
        Description: genai.Ptr("Gets the current temperature for a given location."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The city name, e.g. San Francisco",
                },
            },
            "required": []string{"location"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("What's the temperature in London?"),
                Tools: []interactions.Tool{weatherFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var weatherFunction = new Function
{
    Name = "get_current_temperature",
    Description = "Gets the current temperature for a given location.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city name, e.g. San Francisco",
            },
        },
        ["required"] = new List<string> { "location" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("What's the temperature in London?"),
    Tools = new List<Tool> { Tool.CreateFunction(weatherFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

### Create Chart {#chart}

This example shows how to define a function that generates a bar chart from structured data, demonstrating how the model can use external tools to perform computations or create visual assets:

Python

```python
from google import genai

create_chart_function = {
    "type": "function",
    "name": "create_bar_chart",
    "description": "Creates a bar chart given a title, labels, and values.",
    "parameters": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "The title for the chart."},
            "labels": {"type": "array", "items": {"type": "string"}},
            "values": {"type": "array", "items": {"type": "number"}},
        },
        "required": ["title", "labels", "values"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000.",
    tools=[create_chart_function],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: "Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000.",
  tools: [
    {
      type: "function",
      name: "create_chart",
      description: "Create a chart based on provided data",
      parameters: {
        type: "object",
        properties: {
          chart_type: { type: "string", enum: ["bar", "line", "pie"] },
          data: { type: "string", description: "JSON string of chart data points" },
          title: { type: "string", description: "Title of the chart" },
        },
        required: ["chart_type", "data", "title"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`${step.name}(${JSON.stringify(step.arguments)})`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "Create a bar chart titled '\''Quarterly Sales'\'' with Q1: 50000, Q2: 75000, Q3: 60000.",
    "tools": [{
        "type": "function",
        "name": "create_bar_chart",
        "description": "Creates a bar chart given a title, labels, and values.",
        "parameters": {
          "type": "object",
          "properties": {
            "title": {"type": "string"},
            "labels": {"type": "array", "items": {"type": "string"}},
            "values": {"type": "array", "items": {"type": "number"}}
          },
          "required": ["title", "labels", "values"]
        }
    }]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();

Map<String, Object> properties = new HashMap<>();
Map<String, Object> titleMap = new HashMap<>(); titleMap.put("type", "string"); titleMap.put("description", "The title for the chart."); properties.put("title", titleMap);
Map<String, Object> labelsMap = new HashMap<>(); labelsMap.put("type", "array"); labelsMap.put("items", Collections.singletonMap("type", "string")); properties.put("labels", labelsMap);
Map<String, Object> valuesMap = new HashMap<>(); valuesMap.put("type", "array"); valuesMap.put("items", Collections.singletonMap("type", "number")); properties.put("values", valuesMap);

Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");
parameters.put("properties", properties);
parameters.put("required", Arrays.asList("title", "labels", "values"));

Function createChartFunction =
    Function.builder()
        .name("create_bar_chart")
        .description("Creates a bar chart given a title, labels, and values.")
        .parameters(parameters)
        .build();

CreateModelInteraction params =
    CreateModelInteraction.builder()
        .model(Model.of("gemini-3.6-flash"))
        .input(InteractionsInput.of("Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."))
        .tools(Arrays.asList(createChartFunction))
        .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep functionCall = (FunctionCallStep) step;
      System.out.println(functionCall.name().orElse("") + "(" + functionCall.arguments().orElse(null) + ")");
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

    createChartFunction := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("create_bar_chart"),
        Description: genai.Ptr("Creates a bar chart given a title, labels, and values."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "title": map[string]any{
                    "type":        "string",
                    "description": "The title for the chart.",
                },
                "labels": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "string"},
                },
                "values": map[string]any{
                    "type":  "array",
                    "items": map[string]any{"type": "number"},
                },
            },
            "required": []string{"title", "labels", "values"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."),
                Tools: []interactions.Tool{createChartFunction},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var createChartFunction = new Function
{
    Name = "create_bar_chart",
    Description = "Creates a bar chart given a title, labels, and values.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["title"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The title for the chart.",
            },
            ["labels"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "string" },
            },
            ["values"] = new Dictionary<string, object>
            {
                ["type"] = "array",
                ["items"] = new Dictionary<string, object> { ["type"] = "number" },
            },
        },
        ["required"] = new List<string> { "title", "labels", "values" },
    },
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr(
        "Create a bar chart titled 'Quarterly Sales' with Q1: 50000, Q2: 75000, Q3: 60000."),
    Tools = new List<Tool> { Tool.CreateFunction(createChartFunction) },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
}
```

## How function calling works {#how-it-works}

![](https://www.gstatic.com/cloud-cms/6fae8435a773b720d5db0c8746efb318.png)

Function calling involves a structured interaction between your application, the
model, and external functions:

1. **Define Function Declaration:** Define the function's name, parameters, and
   purpose to the model.
2. **Call LLM with function declarations:** Send user prompt along with the
   function declaration(s) to the model.
3. **Execute Function Code (Your Responsibility):** The model *doesn't*
   execute the function itself. Extract the name and args and execute in
   your application.
4. **Create User friendly response:** Send the result back to the model for a
   final, user-friendly response.

This process can be repeated over multiple turns. The model supports calling
multiple functions in a single turn ([parallel function calling](/docs/function-calling#parallel_function_calling)) and in sequence ([compositional function calling](/docs/function-calling#compositional_function_calling)).

### Step 1: Define a function declaration {#step-1}

Python

```python
set_light_values_declaration = {
    "type": "function",
    "name": "set_light_values",
    "description": "Sets the brightness and color temperature of a light.",
    "parameters": {
        "type": "object",
        "properties": {
            "brightness": {
                "type": "integer",
                "description": "Light level from 0 to 100",
            },
            "color_temp": {
                "type": "string",
                "enum": ["daylight", "cool", "warm"],
                "description": "Color temperature",
            },
        },
        "required": ["brightness", "color_temp"],
    },
}

def set_light_values(brightness: int, color_temp: str) -> dict:
    """Set the brightness and color temperature of a room light."""
    return {"brightness": brightness, "colorTemperature": color_temp}
```

JavaScript

```javascript
const setLightValuesTool = {
  type: 'function',
  name: 'set_light_values',
  description: 'Sets the brightness and color temperature of a light.',
  parameters: {
    type: 'object',
    properties: {
      brightness: { type: 'number', description: 'Light level from 0 to 100' },
      color_temp: { type: 'string', enum: ['daylight', 'cool', 'warm'] },
    },
    required: ['brightness', 'color_temp'],
  },
};

function setLightValues(brightness = 0, color_temp = 'daylight') {
  return { brightness: brightness, colorTemperature: color_temp };
}
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
)

func setLightValues(brightness int, colorTemp string) map[string]any {
    return map[string]any{
        "brightness":       brightness,
        "colorTemperature": colorTemp,
    }
}

func main() {
    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })
    _ = setLightValuesDeclaration
}
```

C#

```csharp
using Google.GenAI.Interactions.Models.Interactions;

var setLightValuesDeclaration = Tool.CreateFunction(new Function
{
    Name = "set_light_values",
    Description = "Sets the brightness and color temperature of a light.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["brightness"] = new Dictionary<string, object>
            {
                ["type"] = "integer",
                ["description"] = "Light level from 0 to 100",
            },
            ["color_temp"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["enum"] = new List<string> { "daylight", "cool", "warm" },
                ["description"] = "Color temperature",
            },
        },
        ["required"] = new List<string> { "brightness", "color_temp" },
    },
});

static Dictionary<string, object> SetLightValues(int brightness, string colorTemp) =>
    new() { ["brightness"] = brightness, ["colorTemperature"] = colorTemp };
```

### Step 2: Call the model with function declarations {#step-2}

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Turn the lights down to a romantic level",
    tools=[set_light_values_declaration],
)

fc_step = next(s for s in interaction.steps if s.type == "function_call")
print(fc_step)
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: 'Turn the lights down to a romantic level',
  tools: [
    {
      type: "function",
      name: "set_light_values",
      description: "Set the brightness and color temperature of a room light.",
      parameters: {
        type: "object",
        properties: {
          brightness: { type: "number", description: "Light level from 0 to 100." },
          color_temp: { type: "string", description: "Color temperature (e.g. daylight, cool_white, warm_white)." },
        },
        required: ["brightness", "color_temp"],
      },
    },
  ],
});

let fcStep;
for (const step of interaction.steps || []) {
  if (step.type === 'function_call') {
    fcStep = step;
    break;
  }
}
console.log(fcStep);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Turn the lights down to a romantic level"),
                Tools: []interactions.Tool{setLightValuesDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    var fcStep *interactions.FunctionCallStep
    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep = step.FunctionCallStep
            break
        }
    }
    fmt.Println(fcStep)
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("Turn the lights down to a romantic level"),
    Tools = new List<Tool> { setLightValuesDeclaration },
});

var fcStep = (response.Interaction?.Steps ?? [])
    .Select(s => s.FunctionCallStep)
    .FirstOrDefault(fc => fc != null);
Console.WriteLine(JsonSerializer.Serialize(fcStep));
```

The model returns a `function_call` step with `type`, `name`, and `arguments`:

```python
type='function_call'
name='set_light_values'
arguments={'color_temp': 'warm', 'brightness': 25}
```

### Step 3: Execute the function {#step-3}

Python

```python
fc_step = next(s for s in interaction.steps if s.type == "function_call")

if fc_step.name == "set_light_values":
    result = set_light_values(**fc_step.arguments)
    print(f"Function execution result: {result}")
```

JavaScript

```javascript
function setLightValues(brightness = 0, color_temp = '') {
  return { brightness: brightness, colorTemperature: color_temp };
}

let fcStep;
for (const step of interaction.steps || []) {
  if (step.type === 'function_call') {
    fcStep = step;
    break;
  }
}

let result;
if (fcStep?.name === 'set_light_values') {
  result = setLightValues(fcStep.arguments?.brightness, fcStep.arguments?.color_temp);
  console.log(`Function execution result: ${JSON.stringify(result)}`);
}
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

func setLightValues(brightness int, colorTemp string) map[string]any {
    return map[string]any{
        "brightness":       brightness,
        "colorTemperature": colorTemp,
    }
}

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Turn the lights down to a romantic level"),
                Tools: []interactions.Tool{setLightValuesDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep := step.FunctionCallStep
            if fcStep.Name == "set_light_values" {
                brightness := 25
                if b, ok := fcStep.Arguments["brightness"].(float64); ok {
                    brightness = int(b)
                }
                colorTemp := "warm"
                if c, ok := fcStep.Arguments["color_temp"].(string); ok {
                    colorTemp = c
                }
                result := setLightValues(brightness, colorTemp)
                fmt.Println("Function execution result:", result)
            }
        }
    }
}
```

C#

```csharp
using System.Text.Json;

Dictionary<string, object>? result = null;
if (fcStep?.Name == "set_light_values" && fcStep.Arguments != null)
{
    var brightness = Convert.ToInt32(fcStep.Arguments["brightness"]);
    var colorTemp = fcStep.Arguments["color_temp"]?.ToString() ?? "warm";
    result = SetLightValues(brightness, colorTemp);
    Console.WriteLine($"Function execution result: {JsonSerializer.Serialize(result)}");
}
```

### Step 4: Send result back to model {#step-4}

Python

```python
final_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "function_result",
            "name": fc_step.name,
            "call_id": fc_step.id,
            "result": [{"type": "text", "text": json.dumps(result)}],
        }
    ],
    tools=[set_light_values_declaration],
    previous_interaction_id=interaction.id,
)

print(final_interaction.output_text)
```

JavaScript

```javascript
const finalInteraction = await client.interactions.create({
  model: 'gemini-helium',
  input: [{
    type: 'function_result',
    name: fcStep.name,
    call_id: fcStep.id,
    result: [{ type: 'text', text: JSON.stringify(result) }]
  }],
  tools: [
    {
      type: "function",
      name: "set_light_values",
      description: "Set the brightness and color temperature of a room light.",
      parameters: {
        type: "object",
        properties: {
          brightness: { type: "number", description: "Light level from 0 to 100." },
          color_temp: { type: "string", description: "Color temperature (e.g. daylight, cool_white, warm_white)." },
        },
        required: ["brightness", "color_temp"],
      },
    },
  ],
  previous_interaction_id: interaction.id,
});

console.log(finalInteraction.output_text);
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Turn the lights down to a romantic level"),
                Tools: []interactions.Tool{setLightValuesDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    var fcStep *interactions.FunctionCallStep
    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep = step.FunctionCallStep
            break
        }
    }

    if fcStep != nil {
        resultJson := `{"brightness": 25, "colorTemperature": "warm"}`
        resultStep := interactions.NewStep(interactions.FunctionResultStep{
            Name:   genai.Ptr(fcStep.Name),
            CallID: fcStep.ID,
            Result: interactions.NewFunctionResultStepResultUnion([]interactions.FunctionResultSubcontent{
                interactions.NewFunctionResultSubcontent(interactions.TextContent{
                    Text: resultJson,
                }),
            }),
        })

        finalResp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
            Body: operations.NewCreateInteractionRequestBody(
                interactions.CreateModelInteraction{
                    Model:                 interactions.Model("gemini-helium"),
                    PreviousInteractionID: resp.Interaction.ID,
                    Tools:                 []interactions.Tool{setLightValuesDeclaration},
                    Input:                 interactions.NewInteractionsInput([]interactions.Step{resultStep}),
                },
            ),
        })
        if err != nil {
            log.Fatal(err)
        }

        fmt.Println(finalResp.Interaction.GetOutputText())
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var resultStep = Step.CreateFunctionResult(new FunctionResultStep
{
    Name = fcStep!.Name,
    CallId = fcStep.Id,
    Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
        new List<FunctionResultSubcontent>
        {
            FunctionResultSubcontent.CreateText(new TextContent
            {
                Text = JsonSerializer.Serialize(result),
            }),
        }),
});

var finalResponse = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    PreviousInteractionId = response.Interaction?.Id,
    Tools = new List<Tool> { setLightValuesDeclaration },
    Input = InteractionsInput.CreateArrayOfStep(new List<Step> { resultStep }),
});

Console.WriteLine(finalResponse.Interaction?.OutputText);
```

> **Note:**
> 
>  Tool declarations aren't stored with the
> interaction. Send the same `tools` array on every request, including requests
> that pass `previous_interaction_id`, as the examples in this step do. If a later
> request leaves tools out, the model only knows about the tools it already
> called. This matters most with
> [tool retrieval](/docs/tool-retrieval#resend-tools).

### Stateless function calling {#stateless-function-calling}

You can also use function calling in stateless mode by managing the conversation history on the client side and setting `store=false`.

In stateless mode, you must pass the full history of the conversation in the `input` field of each subsequent request. This history must include:

1. The initial `user_input` step.
2. All model-generated steps returned in Turn 1 (including `thought` and `function_call` steps) exactly as received.
3. The `function_result` step containing the output of your executed function.

If you use [tool retrieval](/docs/tool-retrieval) with `defer_loading`, the model-generated steps also include `tool_search_call` and `tool_search_result` steps. Send them back unchanged, including their `signature` field, or the next request fails with a `400` error. See [Stateless conversations](/docs/tool-retrieval#stateless).

Python

```python
from google import genai
import json

client = genai.Client()

history = [
    {
        "type": "user_input",
        "content": [{"type": "text", "text": "Turn the lights down to a romantic level"}]
    }
]

interaction = client.interactions.create(
    model="gemini-helium",
    store=False,
    input=history,
    tools=[set_light_values_declaration],
)

for step in interaction.steps:
    history.append(step.model_dump())

fc_step = next(s for s in interaction.steps if s.type == "function_call")
if fc_step.name == "set_light_values":
    result = set_light_values(**fc_step.arguments)

history.append({
    "type": "function_result",
    "name": fc_step.name,
    "call_id": fc_step.id,
    "result": [{"type": "text", "text": json.dumps(result)}],
})

final_interaction = client.interactions.create(
    model="gemini-helium",
    store=False,
    input=history,
    tools=[set_light_values_declaration],
)

print(final_interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

async function main() {
  const history = [
    {
      type: "user_input",
      content: [{ type: "text", text: "Turn the lights down to a romantic level" }]
    }
  ];

  const interaction = await client.interactions.create({
    model: "gemini-helium",
    store: false,
    input: history,
    tools: [setLightValuesTool],
  });

  history.push(...interaction.steps);

  const fcStep = interaction.steps.find(s => s.type === 'function_call');
  let result;
  if (fcStep.name === 'set_light_values') {
    result = setLightValues(fcStep.arguments.brightness, fcStep.arguments.color_temp);
  }

  history.push({
    type: 'function_result',
    name: fcStep.name,
    call_id: fcStep.id,
    result: [{ type: 'text', text: JSON.stringify(result) }]
  });

  const finalInteraction = await client.interactions.create({
    model: 'gemini-helium',
    store: false,
    input: history,
    tools: [setLightValuesTool],
  });

  console.log(finalInteraction.output_text);
}

await main();
```

REST

```shell
# Turn 1: Send request with tools and store: false
RESPONSE1=$(curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "store": false,
    "input": [
      {
        "type": "user_input",
        "content": "Turn the lights down to a romantic level"
      }
    ],
    "tools": [{
      "type": "function",
      "name": "set_light_values",
      "description": "Sets the brightness and color temperature of a light.",
      "parameters": {
        "type": "object",
        "properties": {
          "brightness": {"type": "integer", "description": "Light level from 0 to 100"},
          "color_temp": {"type": "string", "enum": ["daylight", "cool", "warm"]}
        },
        "required": ["brightness", "color_temp"]
      }
    }]
  }')

# Extract model steps (thought, function_call)
MODEL_STEPS=$(echo "$RESPONSE1" | jq '.steps')

# Extract function call details to execute
FC_NAME=$(echo "$RESPONSE1" | jq -r '.steps[] | select(.type=="function_call") | .name')
FC_ID=$(echo "$RESPONSE1" | jq -r '.steps[] | select(.type=="function_call") | .id')

# Assume local execution returns: {"brightness": 25, "colorTemperature": "warm"}
RESULT="{\"brightness\": 25, \"colorTemperature\": \"warm\"}"

# Reconstruct history for Turn 2
HISTORY=$(jq -n \
  --argjson first_input '[{"type": "user_input", "content": "Turn the lights down to a romantic level"}]' \
  --argjson model_steps "$MODEL_STEPS" \
  --arg fc_name "$FC_NAME" \
  --arg fc_id "$FC_ID" \
  --arg result "$RESULT" \
  '$first_input + $model_steps + [{"type": "function_result", "name": $fc_name, "call_id": $fc_id, "result": [{"type": "text", "text": $result}]}]')

# Turn 2: Send the full history
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d "{
    \"model\": \"gemini-helium\",
    \"store\": false,
    \"input\": $HISTORY,
    \"tools\": [{
      \"type\": \"function\",
      \"name\": \"set_light_values\",
      \"description\": \"Sets the brightness and color temperature of a light.\",
      \"parameters\": {
        \"type\": \"object\",
        \"properties\": {
          \"brightness\": {\"type\": \"integer\"},
          \"color_temp\": {\"type\": \"string\"}
        },
        \"required\": [\"brightness\", \"color_temp\"]
      }
    }]
  }"
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    setLightValuesDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_light_values"),
        Description: genai.Ptr("Sets the brightness and color temperature of a light."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{
                    "type":        "integer",
                    "description": "Light level from 0 to 100",
                },
                "color_temp": map[string]any{
                    "type":        "string",
                    "enum":        []string{"daylight", "cool", "warm"},
                    "description": "Color temperature",
                },
            },
            "required": []string{"brightness", "color_temp"},
        },
    })

    history := []interactions.Step{
        interactions.NewStep(interactions.UserInputStep{
            Content: []interactions.Content{
                interactions.NewContent(interactions.TextContent{
                    Text: "Turn the lights down to a romantic level",
                }),
            },
        }),
    }

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Store: genai.Ptr(false),
                Input: interactions.NewInteractionsInput(history),
                Tools: []interactions.Tool{setLightValuesDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    history = append(history, resp.Interaction.Steps...)
    var fcStep *interactions.FunctionCallStep
    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep = step.FunctionCallStep
            break
        }
    }

    if fcStep != nil {
        resultJson := `{"brightness": 25, "colorTemperature": "warm"}`
        history = append(history, interactions.NewStep(interactions.FunctionResultStep{
            Name:   genai.Ptr(fcStep.Name),
            CallID: fcStep.ID,
            Result: interactions.NewFunctionResultStepResultUnion([]interactions.FunctionResultSubcontent{
                interactions.NewFunctionResultSubcontent(interactions.TextContent{
                    Text: resultJson,
                }),
            }),
        }))

        finalResp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
            Body: operations.NewCreateInteractionRequestBody(
                interactions.CreateModelInteraction{
                    Model: interactions.Model("gemini-helium"),
                    Store: genai.Ptr(false),
                    Input: interactions.NewInteractionsInput(history),
                    Tools: []interactions.Tool{setLightValuesDeclaration},
                },
            ),
        })
        if err != nil {
            log.Fatal(err)
        }

        fmt.Println(finalResp.Interaction.GetOutputText())
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var history = new List<Step>
{
    Step.CreateUserInput(new UserInputStep
    {
        Content = new List<Content>
        {
            Content.CreateText(new TextContent { Text = "Turn the lights down to a romantic level" }),
        },
    }),
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Store = false,
    Input = InteractionsInput.CreateArrayOfStep(history),
    Tools = new List<Tool> { setLightValuesDeclaration },
});

if (response.Interaction?.Steps != null)
{
    history.AddRange(response.Interaction.Steps);
}

var fcStep = (response.Interaction?.Steps ?? [])
    .Select(s => s.FunctionCallStep)
    .FirstOrDefault(fc => fc != null);

if (fcStep?.Name == "set_light_values" && fcStep.Arguments != null)
{
    var brightness = Convert.ToInt32(fcStep.Arguments["brightness"]);
    var colorTemp = fcStep.Arguments["color_temp"]?.ToString() ?? "warm";
    var result = SetLightValues(brightness, colorTemp);

    history.Add(Step.CreateFunctionResult(new FunctionResultStep
    {
        Name = fcStep.Name,
        CallId = fcStep.Id,
        Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
            new List<FunctionResultSubcontent>
            {
                FunctionResultSubcontent.CreateText(new TextContent
                {
                    Text = JsonSerializer.Serialize(result),
                }),
            }),
    }));

    var finalResponse = await client.Interactions.CreateAsync(new CreateModelInteraction
    {
        Model = "gemini-helium",
        Store = false,
        Input = InteractionsInput.CreateArrayOfStep(history),
        Tools = new List<Tool> { setLightValuesDeclaration },
    });

    Console.WriteLine(finalResponse.Interaction?.OutputText);
}
```

## Function declarations {#function-declarations}

A function declaration is passed as a tool and includes:

* `type` (string): Must be `"function"` for custom functions.
* `name` (string): Unique function name (use underscores or camelCase).
* `description` (string): Clear explanation of the function's purpose.
* `parameters` (object): Input parameters the function expects.
  *   `type` (string): Overall data type, such as `object`.
  *   `properties` (object): Individual parameters with type and description.
  *   `required` (array): Mandatory parameter names.


> **Note:**
> 
> To add or remove functions partway through a conversation, send the same
> `tools` list every turn and use `added_tools` and `removed_tools` on a
> `system_input` step. Changing the `tools` list between turns invalidates the
> prompt cache. See
> [Add or remove tools mid-conversation](/docs/mid-conversation-instructions#tools).

## Function calling with thinking models {#thinking}

Gemini 3 series models use an internal ["thinking"](/docs/thinking) process that improves function calling. The SDKs automatically handle [thought signatures](/docs/thought-signatures) for you.

## Parallel function calling {#parallel_function_calling}

Call multiple functions at once when they are independent:

Python

```python
power_disco_ball = {"type": "function", "name": "power_disco_ball", "description": "Powers the disco ball.",
    "parameters": {"type": "object", "properties": {"power": {"type": "boolean"}}, "required": ["power"]}}
start_music = {"type": "function", "name": "start_music", "description": "Play music.",
    "parameters": {"type": "object", "properties": {"energetic": {"type": "boolean"}, "loud": {"type": "boolean"}}, "required": ["energetic", "loud"]}}
dim_lights = {"type": "function", "name": "dim_lights", "description": "Dim the lights.",
    "parameters": {"type": "object", "properties": {"brightness": {"type": "number"}}, "required": ["brightness"]}}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Turn this place into a party!",
    tools=[power_disco_ball, start_music, dim_lights],
    generation_config={"tool_choice": "any"},
)

for step in interaction.steps:
    if step.type == "function_call":
        args = ", ".join(f"{key}={val}" for key, val in step.arguments.items())
        print(f"{step.name}({args})")
```

JavaScript

```javascript
const powerDiscoBall = { type: 'function', name: 'power_disco_ball', description: 'Powers the disco ball.',
  parameters: { type: 'object', properties: { power: { type: 'boolean' } }, required: ['power'] } };
const startMusic = { type: 'function', name: 'start_music', description: 'Play music.',
  parameters: { type: 'object', properties: { energetic: { type: 'boolean' }, loud: { type: 'boolean' } }, required: ['energetic', 'loud'] } };
const dimLights = { type: 'function', name: 'dim_lights', description: 'Dim the lights.',
  parameters: { type: 'object', properties: { brightness: { type: 'number' } }, required: ['brightness'] } };

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: 'Turn this place into a party!',
  tools: [powerDiscoBall, startMusic, dimLights],
  generation_config: { tool_choice: 'any' },
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`${step.name}(${JSON.stringify(step.arguments)})`);
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "Turn this place into a party!",
    "tools": [
      {
        "type": "function",
        "name": "power_disco_ball",
        "description": "Powers the disco ball.",
        "parameters": {
          "type": "object",
          "properties": {
            "power": {"type": "boolean"}
          },
          "required": ["power"]
        }
      },
      {
        "type": "function",
        "name": "start_music",
        "description": "Play music.",
        "parameters": {
          "type": "object",
          "properties": {
            "energetic": {"type": "boolean"},
            "loud": {"type": "boolean"}
          },
          "required": ["energetic", "loud"]
        }
      },
      {
        "type": "function",
        "name": "dim_lights",
        "description": "Dim the lights.",
        "parameters": {
          "type": "object",
          "properties": {
            "brightness": {"type": "number"}
          },
          "required": ["brightness"]
        }
      }
    ]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    powerDiscoBall := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("power_disco_ball"),
        Description: genai.Ptr("Powers the disco ball."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "power": map[string]any{"type": "boolean"},
            },
            "required": []string{"power"},
        },
    })

    startMusic := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("start_music"),
        Description: genai.Ptr("Play music."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "energetic": map[string]any{"type": "boolean"},
                "loud":      map[string]any{"type": "boolean"},
            },
            "required": []string{"energetic", "loud"},
        },
    })

    dimLights := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("dim_lights"),
        Description: genai.Ptr("Dim the lights."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "brightness": map[string]any{"type": "number"},
            },
            "required": []string{"brightness"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Turn this place into a party!"),
                Tools: []interactions.Tool{powerDiscoBall, startMusic, dimLights},
                GenerationConfig: &interactions.GenerationConfig{
                    ToolChoice: genai.Ptr(interactions.NewToolChoice(interactions.ToolChoiceTypeAny)),
                },
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Printf("%s(%v)\n", fc.Name, fc.Arguments)
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var powerDiscoBall = Tool.CreateFunction(new Function
{
    Name = "power_disco_ball",
    Description = "Powers the disco ball.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["power"] = new Dictionary<string, object> { ["type"] = "boolean" },
        },
        ["required"] = new List<string> { "power" },
    },
});

var startMusic = Tool.CreateFunction(new Function
{
    Name = "start_music",
    Description = "Play music.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["energetic"] = new Dictionary<string, object> { ["type"] = "boolean" },
            ["loud"] = new Dictionary<string, object> { ["type"] = "boolean" },
        },
        ["required"] = new List<string> { "energetic", "loud" },
    },
});

var dimLights = Tool.CreateFunction(new Function
{
    Name = "dim_lights",
    Description = "Dim the lights.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["brightness"] = new Dictionary<string, object> { ["type"] = "number" },
        },
        ["required"] = new List<string> { "brightness" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("Turn this place into a party!"),
    Tools = new List<Tool> { powerDiscoBall, startMusic, dimLights },
    GenerationConfig = new GenerationConfig
    {
        ToolChoice = ToolChoice.CreateToolChoiceType(ToolChoiceType.Any),
    },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"{fc.Name}({JsonSerializer.Serialize(fc.Arguments)})");
    }
}
```

## Compositional function calling {#compositional_function_calling}

Chain multiple function calls together for complex requests (e.g., get location
first, then get weather for that location).

Python

```python
get_weather_forecast_declaration = {
    "type": "function",
    "name": "get_weather_forecast",
    "description": "Gets the current weather temperature for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "The location"},
        },
        "required": ["location"],
    },
}

set_thermostat_temperature_declaration = {
    "type": "function",
    "name": "set_thermostat_temperature",
    "description": "Sets the thermostat to a desired temperature.",
    "parameters": {
        "type": "object",
        "properties": {
            "temperature": {
                "type": "integer",
                "description": "The temperature in Celsius",
            },
        },
        "required": ["temperature"],
    },
}

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="If it's warmer than 20°C in London, set the thermostat to 20°C, otherwise 18°C.",
    tools=[
        get_weather_forecast_declaration,
        set_thermostat_temperature_declaration,
    ],
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function to call: {step.name}")
        print(f"Arguments: {step.arguments}")
    elif hasattr(step, "content") and step.content:
         for part in step.content:
             if hasattr(part, "text"):
                 print(part.text)
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: "If it's warmer than 20°C in London, set the thermostat to 20°C, otherwise 18°C.",
  tools: [
    {
      type: "function",
      name: "get_weather_forecast",
      description: "Get the weather forecast for a given location and number of days.",
      parameters: {
        type: "object",
        properties: {
          location: { type: "string", description: "The city and state, e.g. San Francisco, CA" },
          days: { type: "number", description: "Number of days for the forecast." },
        },
        required: ["location"],
      },
    },
    {
      type: "function",
      name: "set_thermostat_temperature",
      description: "Set the target temperature for the home thermostat.",
      parameters: {
        type: "object",
        properties: {
          temperature: { type: "number", description: "Target temperature in Fahrenheit." },
        },
        required: ["temperature"],
      },
    },
  ],
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function to call: ${step.name}`);
    console.log(`Arguments: ${JSON.stringify(step.arguments)}`);
  } else if ('content' in step && Array.isArray(step.content)) {
    for (const part of step.content || []) {
      if ('text' in part && part.text) {
        console.log(part.text);
      }
    }
  }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "If it'\''s warmer than 20°C in London, set the thermostat to 20°C, otherwise 18°C.",
    "tools": [
      {
        "type": "function",
        "name": "get_weather_forecast",
        "description": "Gets the current weather temperature for a given location.",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {"type": "string"}
          },
          "required": ["location"]
        }
      },
      {
        "type": "function",
        "name": "set_thermostat_temperature",
        "description": "Sets the thermostat to a desired temperature.",
        "parameters": {
          "type": "object",
          "properties": {
            "temperature": {"type": "integer"}
          },
          "required": ["temperature"]
        }
      }
    ]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    getWeatherForecastDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_weather_forecast"),
        Description: genai.Ptr("Gets the current weather temperature for a given location."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The location",
                },
            },
            "required": []string{"location"},
        },
    })

    setThermostatTemperatureDeclaration := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("set_thermostat_temperature"),
        Description: genai.Ptr("Sets the thermostat to a desired temperature."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "temperature": map[string]any{
                    "type":        "integer",
                    "description": "The temperature in Celsius",
                },
            },
            "required": []string{"temperature"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("If it's warmer than 20°C in London, set the thermostat to 20°C, otherwise 18°C."),
                Tools: []interactions.Tool{getWeatherForecastDeclaration, setThermostatTemperatureDeclaration},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fc := step.FunctionCallStep
            fmt.Println("Function to call:", fc.Name)
            fmt.Println("Arguments:", fc.Arguments)
        } else if step.ModelOutputStep != nil {
            for _, part := range step.ModelOutputStep.Content {
                if part.TextContent != nil {
                    fmt.Println(part.TextContent.Text)
                }
            }
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var getWeatherForecast = Tool.CreateFunction(new Function
{
    Name = "get_weather_forecast",
    Description = "Gets the current weather temperature for a given location.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The location",
            },
        },
        ["required"] = new List<string> { "location" },
    },
});

var setThermostatTemperature = Tool.CreateFunction(new Function
{
    Name = "set_thermostat_temperature",
    Description = "Sets the thermostat to a desired temperature.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["temperature"] = new Dictionary<string, object>
            {
                ["type"] = "integer",
                ["description"] = "The temperature in Celsius",
            },
        },
        ["required"] = new List<string> { "temperature" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr(
        "If it's warmer than 20°C in London, set the thermostat to 20°C, otherwise 18°C."),
    Tools = new List<Tool> { getWeatherForecast, setThermostatTemperature },
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fc)
    {
        Console.WriteLine($"Function to call: {fc.Name}");
        Console.WriteLine($"Arguments: {JsonSerializer.Serialize(fc.Arguments)}");
    }
    else if (step.ModelOutputStep is { } outputStep)
    {
        foreach (var part in outputStep.Content ?? [])
        {
            if (part.TextContent is { } textContent)
            {
                Console.WriteLine(textContent.Text);
            }
        }
    }
}
```

## Scaling to large tool libraries {#tool-retrieval}

Every function declaration you send is billed as input tokens on every request,
and tool selection accuracy declines as the number of candidates grows. Once you
pass roughly 20 to 30 tools, consider [tool retrieval](/docs/tool-retrieval). It
lets the model search your tool library and load only the schemas it needs for
the current task.

Mark the tools you want to withhold with `defer_loading: true` and add a
`tool_search` tool:

```python
tools = [
    {"type": "tool_search"},
    {
        "type": "function",
        "name": "convert_currency",
        "description": "Convert an amount from one currency to another.",
        "defer_loading": True,
        "parameters": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "to": {"type": "string"},
            },
            "required": ["amount", "to"],
        },
    },
]
```

Deferred tools contribute only their name and description to the initial
context. Gemini loads the full schema when it needs it, or you can run the
search yourself with `execution: "client"`. See the
[Tool retrieval](/docs/tool-retrieval) guide.

## Function calling modes {#function_calling_modes}

Control how the model uses tools using `tool_choice` in `generation_config`:

* `auto` (Default): Model decides whether to call a function or respond directly.
* `any`: Model is constrained to always predict a function call.
* `none`: Model is prohibited from making function calls.
* `validated`: Model ensures function schema adherence.

Python

```python
generation_config = {
    "tool_choice": {
        "allowed_tools": {
            "mode": "any",
            "tools": ["get_current_temperature"]
        }
    }
}
```

JavaScript

```javascript
const generation_config = {
  tool_choice: {
    allowed_tools: {
      mode: 'any',
      tools: ['get_current_temperature']
    }
  }
};
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "What is the temperature in Boston?",
    "tools": [{
      "type": "function",
      "name": "get_current_temperature",
      "description": "Gets the current temperature for a given location.",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {"type": "string"}
        },
        "required": ["location"]
      }
    }],
    "generation_config": {
      "tool_choice": {
        "allowed_tools": {
          "mode": "any",
          "tools": ["get_current_temperature"]
        }
      }
    }
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
)

func main() {
    generationConfig := interactions.GenerationConfig{
        ToolChoice: genai.Ptr(interactions.NewToolChoice(interactions.ToolChoiceConfig{
            AllowedTools: &interactions.AllowedTools{
                Mode:  interactions.ToolChoiceTypeAny.ToPointer(),
                Tools: []string{"get_current_temperature"},
            },
        })),
    }
    _ = generationConfig
}
```

C#

```csharp
using Google.GenAI.Interactions.Models.Interactions;

var generationConfig = new GenerationConfig
{
    ToolChoice = ToolChoice.CreateToolChoiceConfig(new ToolChoiceConfig
    {
        AllowedTools = new AllowedTools
        {
            Mode = ToolChoiceType.Any,
            Tools = new List<string> { "get_current_temperature" },
        },
    }),
};
```

## Multi-tool use {#native-tools}

You can enable multiple tools, combining built-in tools with function calling in
the same request. Gemini 4 and Gemini 3 models can combine built-in tools with function
calling out-of-the-box in Interactions. Passing `previous_interaction_id`
automatically circulates the built-in tool context.

Python

```python
from google import genai
import json

client = genai.Client()

get_weather = {
    "type": "function",
    "name": "get_weather",
    "description": "Gets the weather for a requested city.",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "The city and state, e.g. Utqiaġvik, Alaska",
            },
        },
        "required": ["city"],
    },
}

tools = [
    {"type": "google_search"},
    get_weather
]

interaction = client.interactions.create(
    model="gemini-helium",
    input="What is the northernmost city in the United States? What's the weather like there today?",
    tools=tools
)

for step in interaction.steps:
    if step.type == "function_call":
        print(f"Function call: {step.name} (ID: {step.id})")
        result = {"response": "Very cold. 22 degrees Fahrenheit."}
        interaction_2 = client.interactions.create(
            model="gemini-helium",
            previous_interaction_id=interaction.id,
            tools=tools,
            input=[{
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": [{"type": "text", "text": json.dumps(result)}]
            }]
        )

        print(interaction_2.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const weatherTool = {
  type: 'function',
  name: 'get_weather',
  description: 'Gets the weather for a given location.',
  parameters: {
    type: 'object',
    properties: {
      location: {
        type: 'string',
        description: 'The city and state, e.g. San Francisco, CA',
      },
    },
    required: ['location'],
  },
};

const tools = [
  { type: 'google_search' }, // Built-in tool
  weatherTool,
];

const interaction = await client.interactions.create({
  model: 'gemini-helium',
  input: "What is the northernmost city in the United States? What's the weather like there today?",
  tools: tools,
});

for (const step of interaction.steps) {
  if (step.type === 'function_call') {
    console.log(`Function call: ${step.name} (ID: ${step.id})`);
    const result = { response: 'Very cold. 22 degrees Fahrenheit.' };
    const interaction_2 = await client.interactions.create({
      model: 'gemini-helium',
      previous_interaction_id: interaction.id,
      tools: tools,
      input: [
        {
          type: 'function_result',
          name: step.name,
          call_id: step.id,
          result: [{ type: 'text', text: JSON.stringify(result) }],
        },
      ],
    });

    console.log(interaction_2.output_text);
  }
}
```

REST

```shell
# Turn 1: Send request with built-in google_search tool and custom weather tool
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "input": "What is the northernmost city in the United States? What'\''s the weather like there today?",
    "tools": [
      {"type": "google_search"},
      {
        "type": "function",
        "name": "get_weather",
        "description": "Gets the weather for a given location.",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {"type": "string", "description": "The city and state, e.g. San Francisco, CA"}
          },
          "required": ["location"]
        }
      }
    ]
  }'

# Turn 2: Provide function result and pass previous_interaction_id
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "previous_interaction_id": "INTERACTION_ID",
    "tools": [
      {"type": "google_search"},
      {
        "type": "function",
        "name": "get_weather",
        "description": "Gets the weather for a given location.",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {"type": "string", "description": "The city and state, e.g. San Francisco, CA"}
          },
          "required": ["location"]
        }
      }
    ],
    "input": [
      {
        "type": "function_result",
        "name": "get_weather",
        "call_id": "call_123",
        "result": [{"type": "text", "text": "{\"response\": \"Very cold. 22 degrees Fahrenheit.\"}"}]
      }
    ]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    getWeather := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_weather"),
        Description: genai.Ptr("Gets the weather for a requested city."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "city": map[string]any{
                    "type":        "string",
                    "description": "The city and state, e.g. Utqiaġvik, Alaska",
                },
            },
            "required": []string{"city"},
        },
    })

    tools := []interactions.Tool{
        interactions.NewTool(interactions.GoogleSearch{}),
        getWeather,
    }

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("What is the northernmost city in the United States? What's the weather like there today?"),
                Tools: tools,
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            fcStep := step.FunctionCallStep
            fmt.Printf("Function call: %s (ID: %s)\n", fcStep.Name, fcStep.ID)
            resultJson := `{"response": "Very cold. 22 degrees Fahrenheit."}`

            resultStep := interactions.NewStep(interactions.FunctionResultStep{
                Name:   genai.Ptr(fcStep.Name),
                CallID: fcStep.ID,
                Result: interactions.NewFunctionResultStepResultUnion([]interactions.FunctionResultSubcontent{
                    interactions.NewFunctionResultSubcontent(interactions.TextContent{
                        Text: resultJson,
                    }),
                }),
            })

            resp2, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
                Body: operations.NewCreateInteractionRequestBody(
                    interactions.CreateModelInteraction{
                        Model:                 interactions.Model("gemini-helium"),
                        PreviousInteractionID: resp.Interaction.ID,
                        Tools:                 tools,
                        Input:                 interactions.NewInteractionsInput([]interactions.Step{resultStep}),
                    },
                ),
            })
            if err != nil {
                log.Fatal(err)
            }

            fmt.Println(resp2.Interaction.GetOutputText())
        }
    }
}
```

C#

```csharp
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var getWeather = Tool.CreateFunction(new Function
{
    Name = "get_weather",
    Description = "Gets the weather for a requested city.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["city"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city and state, e.g. Utqiaġvik, Alaska",
            },
        },
        ["required"] = new List<string> { "city" },
    },
});

var tools = new List<Tool>
{
    Tool.CreateGoogleSearch(new GoogleSearch()),
    getWeather,
};

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr(
        "What is the northernmost city in the United States? What's the weather like there today?"),
    Tools = tools,
});

foreach (var step in response.Interaction?.Steps ?? [])
{
    if (step.FunctionCallStep is { } fcStep)
    {
        Console.WriteLine($"Function call: {fcStep.Name} (ID: {fcStep.Id})");
        var resultJson = JsonSerializer.Serialize(new { response = "Very cold. 22 degrees Fahrenheit." });

        var resultStep = Step.CreateFunctionResult(new FunctionResultStep
        {
            Name = fcStep.Name,
            CallId = fcStep.Id,
            Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
                new List<FunctionResultSubcontent>
                {
                    FunctionResultSubcontent.CreateText(new TextContent { Text = resultJson }),
                }),
        });

        var response2 = await client.Interactions.CreateAsync(new CreateModelInteraction
        {
            Model = "gemini-helium",
            PreviousInteractionId = response.Interaction?.Id,
            Tools = tools,
            Input = InteractionsInput.CreateArrayOfStep(new List<Step> { resultStep }),
        });

        Console.WriteLine(response2.Interaction?.OutputText);
    }
}
```

## Multimodal function responses {#multimodal}

For Gemini 3 and later models, you can include multimodal content in
the function response parts that you send to the model. The model can process
this multimodal content in its next turn to produce a more informed response.

To include multimodal data in a function response, include it as one or more content blocks in the `result` field of the `function_result` step. Each content block must specify its `type`. The following types are supported:

* **`text`**
* **`image`**: `image/png`, `image/jpeg`, `image/webp`
* **`document`**: `application/pdf`, `text/csv`, and
  [Office and OpenDocument files](/docs/document-processing#office-documents)
  (DOCX, DOC, DOTX, ODT, PPTX, PPT, ODP, XLSX, XLS, ODS)
* **`audio`**: [Supported audio formats](/docs/audio#supported-formats)
* **`video`**: [Supported video formats](/docs/video-understanding#supported-formats)

Each media block accepts either base64-encoded `data` or a `uri`, such as a
[Files API](/docs/files) URI. Files in function results are processed the same
way as the same file in a regular input. See
[Return files by URI](/docs/function-calling#file-uri) for an example.

If a block uses an unsupported MIME type, the API returns a `400
INVALID_ARGUMENT` error that names the field and lists the accepted types.

The following example shows how to send a function response containing image data back to the model in an interaction:

Python

```python
import base64
from google import genai
import requests

client = genai.Client()

tool_call = next(s for s in interaction.steps if s.type == "function_call")

image_path = "https://goo.gle/instrument-img"
image_bytes = requests.get(image_path).content

base64_image_data = base64.b64encode(image_bytes).decode("utf-8")

final_interaction = client.interactions.create(
    model="gemini-helium",
    previous_interaction_id=interaction.id,
    input=[
        {
            "type": "function_result",
            "name": tool_call.name,
            "call_id": tool_call.id,
            "result": [
                {"type": "text", "text": "instrument.jpg"},
                {
                    "type": "image",
                    "mime_type": "image/jpeg",
                    "data": base64_image_data,
                },
            ],
        }
    ],
)

print(final_interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

let toolCall;
for (const s of interaction.steps || []) {
  if (s.type === 'function_call') {
    toolCall = s;
    break;
  }
}

const base64ImageData = "BASE64_IMAGE_DATA";

const finalInteraction = await client.interactions.create({
    model: 'gemini-helium',
    previous_interaction_id: interaction.id,
    input: [{
        type: 'function_result',
        name: (toolCall && toolCall.type === 'function_call' ? toolCall.name : ''),
        call_id: (toolCall && toolCall.type === 'function_call' ? toolCall.id : ''),
        result: [
            { type: 'text', text: 'instrument.jpg' },
            {
                type: 'image',
                mime_type: 'image/jpeg',
                data: base64ImageData,
            }
        ]
    }]
});

console.log(finalInteraction.output_text);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "previous_interaction_id": "INTERACTION_ID",
    "input": [
      {
        "type": "function_result",
        "name": "get_image",
        "call_id": "call_123",
        "result": [
          {"type": "text", "text": "instrument.jpg"},
          {
            "type": "image",
            "mime_type": "image/jpeg",
            "data": "BASE64_IMAGE_DATA"
          }
        ]
      }
    ]
  }'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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

    getInstrumentImage := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_instrument_image"),
        Description: genai.Ptr("Gets an image of an instrument."),
        Parameters: map[string]any{
            "type": "object",
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Show me the instrument."),
                Tools: []interactions.Tool{getInstrumentImage},
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }

    var toolCall *interactions.FunctionCallStep
    for _, step := range resp.Interaction.Steps {
        if step.FunctionCallStep != nil {
            toolCall = step.FunctionCallStep
            break
        }
    }

    if toolCall != nil {
        base64ImageData := "BASE64_IMAGE_DATA"

        resultStep := interactions.NewStep(interactions.FunctionResultStep{
            Name:   genai.Ptr(toolCall.Name),
            CallID: toolCall.ID,
            Result: interactions.NewFunctionResultStepResultUnion([]interactions.FunctionResultSubcontent{
                interactions.NewFunctionResultSubcontent(interactions.TextContent{
                    Text: "instrument.jpg",
                }),
                interactions.NewFunctionResultSubcontent(interactions.ImageContent{
                    MimeType: interactions.ImageContentMimeTypeImageJpeg.ToPointer(),
                    Data:     genai.Ptr(base64ImageData),
                }),
            }),
        })

        finalResp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
            Body: operations.NewCreateInteractionRequestBody(
                interactions.CreateModelInteraction{
                    Model:                 interactions.Model("gemini-helium"),
                    PreviousInteractionID: resp.Interaction.ID,
                    Input:                 interactions.NewInteractionsInput([]interactions.Step{resultStep}),
                },
            ),
        })
        if err != nil {
            log.Fatal(err)
        }

        fmt.Println(finalResp.Interaction.GetOutputText())
    }
}
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var toolCall = (interaction.Steps ?? [])
    .Select(s => s.FunctionCallStep)
    .First(fc => fc != null);

using var httpClient = new HttpClient();
var imageBytes = await httpClient.GetByteArrayAsync("https://goo.gle/instrument-img");
var base64ImageData = Convert.ToBase64String(imageBytes);

var resultStep = Step.CreateFunctionResult(new FunctionResultStep
{
    Name = toolCall.Name,
    CallId = toolCall.Id,
    Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
        new List<FunctionResultSubcontent>
        {
            FunctionResultSubcontent.CreateText(new TextContent { Text = "instrument.jpg" }),
            FunctionResultSubcontent.CreateImage(new ImageContent
            {
                MimeType = ImageContentMimeType.ImageJpeg,
                Data = base64ImageData,
            }),
        }),
});

var finalResponse = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    PreviousInteractionId = interaction.Id,
    Input = InteractionsInput.CreateArrayOfStep(new List<Step> { resultStep }),
});

Console.WriteLine(finalResponse.Interaction?.OutputText);
```

### Return files by URI {#file-uri}

Inline data counts toward the request size limit. For large files, such as
videos, long audio, or multi-page documents, upload the file with the
[Files API](/docs/files) and return its `uri` instead of inline `data`.

The following example shows a `view_file` tool that returns an Excel
spreadsheet and a video by their Files API URIs. For `video` blocks, you can set
`processing` to `"static"` or `"agentic"`. If you don't set it, the same default
applies as for an input video. For details, see
[Agentic video understanding](/docs/video-understanding#agentic-video-understanding).

Python

```python
from google import genai

client = genai.Client()

tool_call = next(s for s in interaction.steps if s.type == "function_call")

# Your tool uploads the files and returns their URIs.
sheet = client.files.upload(
    file="q3_sales.xlsx",
    config={"mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
)
clip = client.files.upload(file="store_walkthrough.mp4")

final_interaction = client.interactions.create(
    model="gemini-helium",
    previous_interaction_id=interaction.id,
    input=[
        {
            "type": "function_result",
            "name": tool_call.name,
            "call_id": tool_call.id,
            "result": [
                {"type": "text", "text": "{\"status\": \"ok\"}"},
                {
                    "type": "document",
                    "uri": sheet.uri,
                    "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                },
                {
                    "type": "video",
                    "uri": clip.uri,
                    "mime_type": "video/mp4",
                    "processing": "agentic",
                },
            ],
        }
    ],
)

print(final_interaction.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const client = new GoogleGenAI({});

const toolCall = interaction.steps.find(s => s.type === 'function_call');

// Your tool uploads the files and returns their URIs.
const sheet = await client.files.upload({
    file: 'q3_sales.xlsx',
    config: { mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' },
});
const clip = await client.files.upload({ file: 'store_walkthrough.mp4' });

const finalInteraction = await client.interactions.create({
    model: 'gemini-helium',
    previous_interaction_id: interaction.id,
    input: [{
        type: 'function_result',
        name: toolCall.name,
        call_id: toolCall.id,
        result: [
            { type: 'text', text: '{"status": "ok"}' },
            {
                type: 'document',
                uri: sheet.uri,
                mime_type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            },
            {
                type: 'video',
                uri: clip.uri,
                mime_type: 'video/mp4',
                processing: 'agentic',
            }
        ]
    }]
});

console.log(finalInteraction.output_text);
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var toolCall = (interaction.Steps ?? [])
    .Select(s => s.FunctionCallStep)
    .First(fc => fc != null);

// Your tool uploads the files and returns their URIs.
var sheet = await client.Files.UploadAsync(
    "q3_sales.xlsx",
    new Google.GenAI.Types.UploadFileConfig
    {
        MimeType = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    });
var clip = await client.Files.UploadAsync("store_walkthrough.mp4");

var resultStep = Step.CreateFunctionResult(new FunctionResultStep
{
    Name = toolCall.Name,
    CallId = toolCall.Id,
    Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
        new List<FunctionResultSubcontent>
        {
            FunctionResultSubcontent.CreateText(new TextContent { Text = """{"status": "ok"}""" }),
            FunctionResultSubcontent.CreateDocument(new DocumentContent
            {
                Uri = sheet.Uri,
                MimeType = DocumentContentMimeType.Of(
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
            }),
            FunctionResultSubcontent.CreateVideo(new VideoContent
            {
                Uri = clip.Uri,
                MimeType = VideoContentMimeType.VideoMp4,
                Processing = Processing.CreateProcessingEnum(ProcessingEnum.Agentic),
            }),
        }),
});

var finalResponse = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    PreviousInteractionId = interaction.Id,
    Input = InteractionsInput.CreateArrayOfStep(new List<Step> { resultStep }),
});

Console.WriteLine(finalResponse.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gemini-helium",
    "previous_interaction_id": "INTERACTION_ID",
    "input": [
      {
        "type": "function_result",
        "name": "view_file",
        "call_id": "call_123",
        "result": [
          {"type": "text", "text": "{\"status\": \"ok\"}"},
          {
            "type": "document",
            "uri": "https://generativelanguage.googleapis.com/v1beta/files/SHEET_FILE_ID",
            "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
          },
          {
            "type": "video",
            "uri": "https://generativelanguage.googleapis.com/v1beta/files/VIDEO_FILE_ID",
            "mime_type": "video/mp4",
            "processing": "agentic"
          }
        ]
      }
    ]
  }'
```

### Slice and inspect files in function responses {#file-inspection-options}

Your tools can return sliced pages, spreadsheet ranges, or media clips inside a
top-level `function_result` block using the same `processing` and `resolution`
fields. The model receives file metadata (page counts and worksheet names)
automatically so it can request narrower ranges on later turns.

See
[Customize document, presentation, and spreadsheet processing](/docs/document-processing#customize-document-processing),
[Customize video processing](/docs/video-understanding#customize-video-processing),
and [Clip audio intervals](/docs/audio#clipping-intervals) for all available
options.

Python

```python
from google import genai

client = genai.Client()

manual_file = client.files.upload(file="service_manual.pdf")

tools = [
    {
        "type": "function",
        "name": "inspect_document_pages",
        "description": "Load specific pages of service_manual.pdf.",
        "parameters": {
            "type": "object",
            "properties": {
                "start_page": {"type": "integer", "description": "1-indexed start page."},
                "end_page": {"type": "integer", "description": "1-indexed end page."},
            },
            "required": ["start_page", "end_page"],
        },
    }
]

turn1 = client.interactions.create(
    model="gemini-helium",
    tools=tools,
    input="Use inspect_document_pages to read pages 14-16 of service_manual.pdf.",
)

call = next(s for s in turn1.steps if s.type == "function_call")

turn2 = client.interactions.create(
    model="gemini-helium",
    previous_interaction_id=turn1.id,
    tools=tools,
    input=[
        {
            "type": "function_result",
            "call_id": call.id,
            "name": call.name,
            "result": [
                {
                    "type": "document",
                    "uri": manual_file.uri,
                    "mime_type": "application/pdf",
                    "resolution": "high",
                    "processing": {
                        "type": "static",
                        "page_options": {
                            "start_page": call.arguments["start_page"],
                            "end_page": call.arguments["end_page"],
                            "content_layers": ["page_image"],
                        },
                    },
                }
            ],
        }
    ],
)

print(turn2.output_text)
```

JavaScript

```javascript
import { GoogleGenAI } from "@google/genai";

const ai = new GoogleGenAI({});

const manualFile = await ai.files.upload({
  file: "service_manual.pdf",
  config: { mimeType: "application/pdf" },
});

const tools = [
  {
    type: "function",
    name: "inspect_document_pages",
    description: "Load specific pages of service_manual.pdf.",
    parameters: {
      type: "object",
      properties: {
        start_page: { type: "integer", description: "1-indexed start page." },
        end_page: { type: "integer", description: "1-indexed end page." },
      },
      required: ["start_page", "end_page"],
    },
  },
];

const turn1 = await ai.interactions.create({
  model: "gemini-helium",
  tools,
  input: "Use inspect_document_pages to read pages 14-16 of service_manual.pdf.",
});

const toolCall = turn1.steps.find((s) => s.type === "function_call");

const turn2 = await ai.interactions.create({
  model: "gemini-helium",
  previous_interaction_id: turn1.id,
  tools,
  input: [
    {
      type: "function_result",
      call_id: toolCall.id,
      name: toolCall.name,
      result: [
        {
          type: "document",
          uri: manualFile.uri,
          mime_type: "application/pdf",
          resolution: "high",
          processing: {
            type: "static",
            page_options: {
              start_page: toolCall.arguments.start_page,
              end_page: toolCall.arguments.end_page,
              content_layers: ["page_image"],
            },
          },
        },
      ],
    },
  ],
});

console.log(turn2.output_text);
```

C#

```csharp
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var manualFile = await client.Files.UploadAsync("service_manual.pdf");

var tools = new List<Tool>
{
    Tool.CreateFunction(new Function
    {
        Name = "inspect_document_pages",
        Description = "Load specific pages of service_manual.pdf.",
        Parameters = new Dictionary<string, object>
        {
            ["type"] = "object",
            ["properties"] = new Dictionary<string, object>
            {
                ["start_page"] = new Dictionary<string, object>
                {
                    ["type"] = "integer",
                    ["description"] = "1-indexed start page.",
                },
                ["end_page"] = new Dictionary<string, object>
                {
                    ["type"] = "integer",
                    ["description"] = "1-indexed end page.",
                },
            },
            ["required"] = new List<string> { "start_page", "end_page" },
        },
    }),
};

var turn1 = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Tools = tools,
    Input = InteractionsInput.CreateStr(
        "Use inspect_document_pages to read pages 14-16 of service_manual.pdf."),
});

var call = (turn1.Interaction?.Steps ?? [])
    .Select(s => s.FunctionCallStep)
    .OfType<FunctionCallStep>()
    .First();

var startPage = Convert.ToInt32(call.Arguments!["start_page"]);
var endPage = Convert.ToInt32(call.Arguments["end_page"]);

var resultStep = Step.CreateFunctionResult(new FunctionResultStep
{
    CallId = call.Id,
    Name = call.Name,
    Result = FunctionResultStepResultUnion.CreateArrayOfFunctionResultSubcontent(
        new List<FunctionResultSubcontent>
        {
            FunctionResultSubcontent.CreateDocument(new DocumentContent
            {
                Uri = manualFile.Uri,
                MimeType = DocumentContentMimeType.ApplicationPdf,
                Resolution = MediaResolution.High,
                Processing = DocumentProcessing.CreateDocumentMediaProcessing(
                    DocumentMediaProcessing.CreateDocumentStaticMediaProcessing(
                        new DocumentStaticMediaProcessing
                        {
                            PageOptions = new PageProcessingOptions
                            {
                                StartPage = startPage,
                                EndPage = endPage,
                                ContentLayers = new List<PageProcessingOptionsContentLayer>
                                {
                                    PageProcessingOptionsContentLayer.PageImage,
                                },
                            },
                        })),
            }),
        }),
});

var turn2 = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    PreviousInteractionId = turn1.Interaction?.Id,
    Tools = tools,
    Input = InteractionsInput.CreateArrayOfStep(new List<Step> { resultStep }),
});

Console.WriteLine(turn2.Interaction?.OutputText);
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1/interactions" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "model": "gemini-helium",
    "previous_interaction_id": "INTERACTION_ID",
    "input": [
      {
        "type": "function_result",
        "call_id": "CALL_ID",
        "name": "inspect_document_pages",
        "result": [
          {
            "type": "document",
            "uri": "https://generativelanguage.googleapis.com/v1beta/files/MANUAL_FILE_ID",
            "mime_type": "application/pdf",
            "resolution": "high",
            "processing": {
              "type": "static",
              "page_options": {
                "start_page": 14,
                "end_page": 16,
                "content_layers": ["page_image"]
              }
            }
          }
        ]
      }
    ]
  }'
```

## Function calling with Structured output {#structured-output}

For Gemini 3 series models, combine function calling with
[structured output](/docs/structured-output) for
consistently formatted responses.

## Remote MCP (Model Context Protocol) {#mcp}

Interactions API supports connecting to remote MCP servers to give the model access to external tools and services. You provide the server `name` and `url` in the tools configuration.

When using Remote MCP, be aware of the following constraints:

* **Server types**: Remote MCP only works with Streamable HTTP servers. SSE (Server-Sent Events) servers are not supported.
* **Naming**: MCP server names should not include the `-` character. Use `snake_case` server names instead.

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `type` | `string` | Yes | Must be `"mcp_server"`. |
| `name` | `string` | No | A display name for the MCP server. |
| `url` | `string` | No | The full URL for the MCP server endpoint. |
| `headers` | `object` | No | Key-value pairs sent as HTTP headers with every request to the server (for example, authentication tokens). |
| `allowed_tools` | `array` | No | Restrict which tools from the server the agent may call. |

### Example

Python

```python
from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-helium",
    input="Check the weather in San Francisco.",
    tools=[
        {
            "type": "mcp_server",
            "name": "weather",
            "url": "https://gemini-api-demos.uc.r.appspot.com/mcp",
        }
    ]
)
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const interaction = await client.interactions.create({
    model: 'gemini-helium',
    input: 'Check the weather in San Francisco.',
    tools: [
        {
            type: 'mcp_server',
            name: 'weather',
            url: 'https://gemini-api-demos.uc.r.appspot.com/mcp'
        }
    ]
});
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
-d '{
    "model": "gemini-helium",
    "input": "Check the weather in San Francisco.",
    "tools": [
        {
            "type": "mcp_server",
            "name": "weather",
            "url": "https://gemini-api-demos.uc.r.appspot.com/mcp"
        }
    ]
}'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
    }
  }
}
```

Go

```go
package main

import (
    "context"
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

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model: interactions.Model("gemini-helium"),
                Input: interactions.NewInteractionsInput("Check the weather in San Francisco."),
                Tools: []interactions.Tool{
                    interactions.NewTool(interactions.MCPServer{
                        Name: genai.Ptr("weather"),
                        URL:  genai.Ptr("https://gemini-api-demos.uc.r.appspot.com/mcp"),
                    }),
                },
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }
    _ = resp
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
    Input = InteractionsInput.CreateStr("Check the weather in San Francisco."),
    Tools = new List<Tool>
    {
        Tool.CreateMcpServer(new MCPServer
        {
            Name = "weather",
            Url = "https://gemini-api-demos.uc.r.appspot.com/mcp",
        }),
    },
});
```

## Stream tool calls {#streaming-tool-calls}

When using tools with streaming, the model generates function calls as a
sequence of `step.delta` events on the stream. Tool arguments can be streamed
as partial arguments using `arguments`. You must aggregate these deltas to
reconstruct the complete tool calls before executing them.

Python

```python
import json
from google import genai

client = genai.Client()

weather_tool = {
    "type": "function",
    "name": "get_weather",
    "description": "Gets the weather for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "The city and state"}
        },
        "required": ["location"]
    }
}

stream = client.interactions.create(
    model="gemini-helium",
    input="What is the weather in Paris?",
    tools=[weather_tool],
    stream=True
)

current_calls = {}
tool_calls = []

for event in stream:
    if event.event_type == "step.start":
        if event.step.type == "function_call":
            current_calls[event.index] = {
                "id": event.step.id,
                "name": event.step.name,
                "arguments": ""
            }
            if hasattr(event.step, "arguments") and event.step.arguments:
                if isinstance(event.step.arguments, dict):
                    current_calls[event.index]["arguments"] = json.dumps(event.step.arguments)
                else:
                    current_calls[event.index]["arguments"] = event.step.arguments
    elif event.event_type == "step.delta":
        if event.delta.type == "arguments":
            if event.index in current_calls:
                current_calls[event.index]["arguments"] += event.delta.partial_arguments
        elif event.delta.type == "text":
            print(event.delta.text, end="", flush=True)

    elif event.event_type == "interaction.completed":
        for index, call in current_calls.items():
            args = call["arguments"]
            if args:
                args = json.loads(args)
            else:
                args = {}

            tool_calls.append({
                "type": "function_call",
                "id": call["id"],
                "name": call["name"],
                "arguments": args
            })

        print(f"\nFinal tool calls ready to execute:")
        print(json.dumps(tool_calls, indent=2))
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({});

const stream = await client.interactions.create({
    model: 'gemini-helium',
    input: 'What is the weather in Paris?',
    tools: [
        {
            type: 'function',
            name: 'get_weather',
            description: 'Gets the weather for a given location.',
            parameters: {
                type: 'object',
                properties: {
                    location: { type: 'string', description: 'The city and state' }
                },
                required: ['location']
            }
        }
    ],
    stream: true,
});

const currentCalls = [];
let toolCalls = [];

for await (const event of stream) {
    const evType = event.event_type;
    if (evType === 'step.start') {
        if (event.step.type === 'function_call') {
            currentCalls[event.index] = {
                id: event.step.id,
                name: event.step.name,
                arguments: ''
            };
            if (event.step.arguments) {
                if (typeof event.step.arguments === 'object') {
                    currentCalls[event.index].arguments = JSON.stringify(event.step.arguments);
                } else {
                    currentCalls[event.index].arguments = event.step.arguments;
                }
            }
        }
    } else if (evType === 'step.delta') {
        if (event.delta.type === 'arguments_delta') {
            if (currentCalls[event.index]) {
                currentCalls[event.index].arguments += event.delta.arguments ?? '';
            }
        } else if (event.delta.type === 'text') {
            process.stdout.write(event.delta.text ?? '');
        }
    } else if (evType === 'step.stop') {
        toolCalls = currentCalls.map((call) => ({
            type: 'function_call',
            id: call.id,
            name: call.name,
            arguments: call.arguments ? JSON.parse(call.arguments) : {}
        }));
        console.log('\nFinal tool calls ready to execute:');
        console.log(JSON.stringify(toolCalls, null, 2));
    }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions?alt=sse" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
-d '{
    "model": "gemini-helium",
    "input": "What is the weather in Paris?",
    "tools": [{
        "type": "function",
        "name": "get_weather",
        "description": "Gets the weather for a given location.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "The city and state"}
            },
            "required": ["location"]
        }
    }],
    "stream": true
}'
```

Java

```java
import com.google.genai.Client;
import com.google.genai.gaos.models.interactions.CreateModelInteraction;
import com.google.genai.gaos.models.interactions.Function;
import com.google.genai.gaos.models.interactions.FunctionCallStep;
import com.google.genai.gaos.models.interactions.Interaction;
import com.google.genai.gaos.models.interactions.InteractionsInput;
import com.google.genai.gaos.models.interactions.Model;
import com.google.genai.gaos.models.interactions.Step;
import com.google.genai.gaos.models.operations.CreateInteractionRequestBody;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

Client client = new Client();
Map<String, Object> parameters = new HashMap<>();
parameters.put("type", "object");

Function function = Function.builder()
    .name("custom_function")
    .description("A custom function.")
    .parameters(parameters)
    .build();

CreateModelInteraction params = CreateModelInteraction.builder()
    .model(Model.of("gemini-3.6-flash"))
    .input(InteractionsInput.of("Call the function."))
    .tools(Arrays.asList(function))
    .build();

Interaction interaction =
    client.interactions.create(CreateInteractionRequestBody.of(params)).interaction().get();

if (interaction.steps().isPresent()) {
  for (Step step : interaction.steps().get()) {
    if (step instanceof FunctionCallStep) {
      FunctionCallStep fc = (FunctionCallStep) step;
      System.out.println("Function: " + fc.name().orElse(""));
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
    "strings"

    "google.golang.org/genai"
    "google.golang.org/genai/interactions/models/interactions"
    "google.golang.org/genai/interactions/models/operations"
)

type callState struct {
    id        string
    name      string
    arguments *strings.Builder
}

func main() {
    ctx := context.Background()
    client, err := genai.NewClient(ctx, nil)
    if err != nil {
        log.Fatal(err)
    }

    weatherTool := interactions.NewTool(interactions.Function{
        Name:        genai.Ptr("get_weather"),
        Description: genai.Ptr("Gets the weather for a given location."),
        Parameters: map[string]any{
            "type": "object",
            "properties": map[string]any{
                "location": map[string]any{
                    "type":        "string",
                    "description": "The city and state",
                },
            },
            "required": []string{"location"},
        },
    })

    resp, err := client.Interactions.Create(ctx, operations.CreateInteractionRequest{
        Body: operations.NewCreateInteractionRequestBody(
            interactions.CreateModelInteraction{
                Model:  interactions.Model("gemini-helium"),
                Input:  interactions.NewInteractionsInput("What is the weather in Paris?"),
                Tools:  []interactions.Tool{weatherTool},
                Stream: genai.Ptr(true),
            },
        ),
    })
    if err != nil {
        log.Fatal(err)
    }
    defer resp.InteractionSSEStreamEvent.Close()

    currentCalls := make(map[int]*callState)
    var toolCalls []map[string]any

    for resp.InteractionSSEStreamEvent.Next() {
        event := resp.InteractionSSEStreamEvent.Value()
        if stepStart := event.GetDataStepStart(); stepStart != nil {
            if fcStep := stepStart.GetStepFunctionCall(); fcStep != nil {
                idx := stepStart.Index
                builder := &strings.Builder{}
                if len(fcStep.Arguments) > 0 {
                    builder.WriteString(fmt.Sprint(fcStep.Arguments))
                }
                currentCalls[idx] = &callState{
                    id:        fcStep.ID,
                    name:      fcStep.Name,
                    arguments: builder,
                }
            }
        } else if stepDelta := event.GetDataStepDelta(); stepDelta != nil {
            idx := stepDelta.Index
            if argsDelta := stepDelta.GetDeltaArgumentsDelta(); argsDelta != nil {
                if argsDelta.Arguments != nil {
                    if call, ok := currentCalls[idx]; ok {
                        call.arguments.WriteString(*argsDelta.Arguments)
                    }
                }
            } else if textDelta := stepDelta.GetDeltaText(); textDelta != nil {
                fmt.Print(textDelta.GetText())
            }
        } else if completed := event.GetDataInteractionCompleted(); completed != nil {
            for _, call := range currentCalls {
                toolCalls = append(toolCalls, map[string]any{
                    "type":      "function_call",
                    "id":        call.id,
                    "name":      call.name,
                    "arguments": call.arguments.String(),
                })
            }
            fmt.Println("\nFinal tool calls ready to execute:")
            fmt.Println(toolCalls)
        }
    }
}
```

C#

```csharp
using System.Text;
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client();

var weatherTool = Tool.CreateFunction(new Function
{
    Name = "get_weather",
    Description = "Gets the weather for a given location.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["location"] = new Dictionary<string, object>
            {
                ["type"] = "string",
                ["description"] = "The city and state",
            },
        },
        ["required"] = new List<string> { "location" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("What is the weather in Paris?"),
    Tools = new List<Tool> { weatherTool },
    Stream = true,
});

var currentCalls = new Dictionary<int, (string Id, string Name, StringBuilder Args)>();

if (response.InteractionSSEStreamEvent != null)
{
    await foreach (var sseEvent in response.InteractionSSEStreamEvent)
    {
        if (sseEvent.GetDataStepStart() is { } stepStart
            && stepStart.GetStepFunctionCall() is { } fcStep)
        {
            var argsBuilder = new StringBuilder();
            if (fcStep.Arguments is { Count: > 0 })
            {
                argsBuilder.Append(JsonSerializer.Serialize(fcStep.Arguments));
            }
            currentCalls[stepStart.Index] = (fcStep.Id, fcStep.Name, argsBuilder);
        }
        else if (sseEvent.GetDataStepDelta() is { } stepDelta)
        {
            if (stepDelta.GetDeltaArgumentsDelta() is { Arguments: not null } argsDelta
                && currentCalls.TryGetValue(stepDelta.Index, out var call))
            {
                call.Args.Append(argsDelta.Arguments);
            }
            else if (stepDelta.GetDeltaText() is { } textDelta)
            {
                Console.Write(textDelta.Text);
            }
        }
        else if (sseEvent.GetDataInteractionCompleted() != null)
        {
            var toolCalls = currentCalls.Values.Select(c => new
            {
                type = "function_call",
                id = c.Id,
                name = c.Name,
                arguments = c.Args.Length > 0
                    ? JsonSerializer.Deserialize<Dictionary<string, object>>(c.Args.ToString())
                    : new Dictionary<string, object>(),
            }).ToList();

            Console.WriteLine("\nFinal tool calls ready to execute:");
            Console.WriteLine(JsonSerializer.Serialize(
                toolCalls, new JsonSerializerOptions { WriteIndented = true }));
        }
    }
}
```

### Stream function call arguments (Preview) {#stream-function-call-arguments}

By default, the API buffers function call arguments until the full call completes. On `v1beta` with Gemini 3 and later models, set `stream_function_call_arguments` to `true` inside `generation_config` to receive partial JSON chunks in `arguments_delta` events as the model generates them. This keeps connections active during large tool calls, such as writing files.

Python

```python
import json
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})

write_file_tool = {
    "type": "function",
    "name": "write_file",
    "description": "Writes text content to a file.",
    "parameters": {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"},
        },
        "required": ["path", "content"],
    },
}

stream = client.interactions.create(
    model="gemini-helium",
    input="Write a haiku about rain to rain.txt.",
    tools=[write_file_tool],
    generation_config={
        "stream_function_call_arguments": True,
        "tool_choice": "validated",
    },
    stream=True,
)

buffers = {}
for event in stream:
    if event.event_type == "step.start" and event.step.type == "function_call":
        buffers[event.index] = {"name": event.step.name, "arguments": ""}
    elif event.event_type == "step.delta" and event.delta.type == "arguments_delta":
        chunk = event.delta.arguments or ""
        buffers[event.index]["arguments"] += chunk
        print(chunk, end="", flush=True)
    elif event.event_type == "step.stop" and event.index in buffers:
        call = buffers[event.index]
        print(f"\n{call['name']}: {json.loads(call['arguments'])}")
```

JavaScript

```javascript
import { GoogleGenAI } from '@google/genai';

const client = new GoogleGenAI({ httpOptions: { apiVersion: 'v1beta' } });

const stream = await client.interactions.create({
  model: 'gemini-helium',
  input: 'Write a haiku about rain to rain.txt.',
  tools: [
    {
      type: 'function',
      name: 'write_file',
      description: 'Writes text content to a file.',
      parameters: {
        type: 'object',
        properties: {
          path: { type: 'string' },
          content: { type: 'string' },
        },
        required: ['path', 'content'],
      },
    },
  ],
  generation_config: {
    stream_function_call_arguments: true,
    tool_choice: 'validated',
  },
  stream: true,
});

const buffers = {};
for await (const event of stream) {
  if (event.event_type === 'step.start' && event.step.type === 'function_call') {
    buffers[event.index] = { name: event.step.name, arguments: '' };
  } else if (event.event_type === 'step.delta' && event.delta.type === 'arguments_delta') {
    const chunk = event.delta.arguments ?? '';
    buffers[event.index].arguments += chunk;
    process.stdout.write(chunk);
  } else if (event.event_type === 'step.stop' && buffers[event.index]) {
    const call = buffers[event.index];
    console.log(`\n${call.name}:`, JSON.parse(call.arguments));
  }
}
```

C#

```csharp
using System.Text;
using System.Text.Json;
using Google.GenAI;
using Google.GenAI.Interactions.Models.Interactions;

var client = new Client(httpOptions: new Google.GenAI.Types.HttpOptions { ApiVersion = "v1beta" });

var writeFileTool = Tool.CreateFunction(new Function
{
    Name = "write_file",
    Description = "Writes text content to a file.",
    Parameters = new Dictionary<string, object>
    {
        ["type"] = "object",
        ["properties"] = new Dictionary<string, object>
        {
            ["path"] = new Dictionary<string, object> { ["type"] = "string" },
            ["content"] = new Dictionary<string, object> { ["type"] = "string" },
        },
        ["required"] = new List<string> { "path", "content" },
    },
});

var response = await client.Interactions.CreateAsync(new CreateModelInteraction
{
    Model = "gemini-helium",
    Input = InteractionsInput.CreateStr("Write a haiku about rain to rain.txt."),
    Tools = new List<Tool> { writeFileTool },
    GenerationConfig = new GenerationConfig
    {
        StreamFunctionCallArguments = true,
        ToolChoice = ToolChoice.CreateToolChoiceType(ToolChoiceType.Validated),
    },
    Stream = true,
});

var buffers = new Dictionary<int, (string Name, StringBuilder Arguments)>();

if (response.InteractionSSEStreamEvent != null)
{
    await foreach (var sseEvent in response.InteractionSSEStreamEvent)
    {
        if (sseEvent.GetDataStepStart() is { } stepStart
            && stepStart.GetStepFunctionCall() is { } fcStep)
        {
            buffers[stepStart.Index] = (fcStep.Name, new StringBuilder());
        }
        else if (sseEvent.GetDataStepDelta() is { } stepDelta
            && stepDelta.GetDeltaArgumentsDelta() is { } argsDelta
            && buffers.TryGetValue(stepDelta.Index, out var call))
        {
            var chunk = argsDelta.Arguments ?? "";
            call.Arguments.Append(chunk);
            Console.Write(chunk);
        }
        else if (sseEvent.GetDataStepStop() is { } stepStop
            && buffers.TryGetValue(stepStop.Index, out var finished))
        {
            var parsed = JsonSerializer.Deserialize<JsonElement>(finished.Arguments.ToString());
            Console.WriteLine($"\n{finished.Name}: {parsed}");
        }
    }
}
```

REST

```shell
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions?alt=sse" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{
    "model": "gemini-helium",
    "input": "Write a haiku about rain to rain.txt.",
    "generation_config": {
      "stream_function_call_arguments": true,
      "tool_choice": "validated"
    },
    "tools": [{
      "type": "function",
      "name": "write_file",
      "description": "Writes text content to a file.",
      "parameters": {
        "type": "object",
        "properties": {
          "path": {"type": "string"},
          "content": {"type": "string"}
        },
        "required": ["path", "content"]
      }
    }],
    "stream": true
  }'
```

Example SSE response for the function call step:

```none
event: step.start
data: {"index":1,"step":{"id":"WjGHtKV3","signature":"...","type":"function_call","name":"write_file","arguments":{}},"event_type":"step.start"}

event: step.delta
data: {"index":1,"delta":{"arguments":"{\"content\":\"Soft rain taps the pane,\\nCool","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":" drops wake the quiet earth.\\n","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"\"","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":",\"path\":\"rain.txt","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"\"","type":"arguments_delta"},"event_type":"step.delta"}

event: step.delta
data: {"index":1,"delta":{"arguments":"}","type":"arguments_delta"},"event_type":"step.delta"}

event: step.stop
data: {"index":1,"event_type":"step.stop"}
```

Requirements and tradeoffs:

* Pair with `tool_choice: "validated"` when possible. Streaming disables automatic server-side retry for malformed calls, so [validated mode](/docs/function-calling#function_calling_modes) enforces schema adherence while decoding.
* Accumulate `arguments_delta` strings per step `index`, and parse JSON only on `step.stop`.
* The API returns HTTP `400` in any of the following cases:
  *   `stream` is not `true`.
  *   `tool_choice` is `none`.
  *   Any tool is not a client-side `function` (including built-in tools and remote MCP servers).
  *   A function declares `file_reference` parameters.


## Best practices {#best-practices}

* **Function and Parameter Descriptions:** Be clear and specific.
* **Naming:** Use descriptive names without spaces or special characters.
* **Strong Typing:** Use specific types (integer, string, enum).
* **Tool Selection:** Keep active set to 10-20 tools maximum.
* **Prompt Engineering:** Provide context and instructions.
* **Validation:** Validate function calls before executing.
* **Error Handling:** Implement robust error handling.
* **Security:** Use appropriate authentication for external APIs.

## Workarounds for pre-tool text requirements {#workarounds-for-pre-tool-text-requirements}

**Issue:** If your prompt requires the model to output structured text (XML, YAML, JSON, etc.) (e.g., `<UPDATE>...</UPDATE>`) immediately before making a tool call, the tool call may occasionally fail with `Malformed_Function_Call`.

**Solutions:** The following workarounds resolve this issue:

* **PREFERRED:** Instruct the model to put its pre-tool notes inside a dedicated `update()` function call instead of raw text (details below).
* Instruct the model to write notes as Markdown headers (`# UPDATE`, `## PLAN`) instead of structured text.
* Do not require the model to output text before tool calls.

### Preferred workaround: Wrap working notes in a dedicated function call {#preferred-workaround}

Instead of the original instruction:

```html
Before calling a tool, in every response you MUST first output a single `<UPDATE>` part as specified, don't skip this part or any of required sub-tags within `<UPDATE>`.
```

Use this updated instruction:

```html
Before calling any other tool, in every response you MUST first call `update` with all required parameters (previous_step, plan, next_step, external).
```

And update all references to the old `<UPDATE>` XML format in the customer request. Then add the corresponding function declaration for the update function:

```json
{
  "name": "update",
  "description": "Update working notes (previous step analysis, plan, next step, external note).",
  "parameters": {
    "type": "OBJECT",
    "properties": {
      "previous_step": {
        "type": "STRING",
        "description": "Key findings and outcomes since the previous step."
      },
      "plan": {
        "type": "STRING",
        "description": "The current status of the plan."
      },
      "next_step": {
        "type": "STRING",
        "description": "Brief explanation of the immediate next action according to the plan."
      },
      "external": {
        "type": "STRING",
        "description": "A short, plain-language note shown to the User about what you are ABOUT TO DO next."
      }
    },
    "required": [
      "previous_step",
      "plan",
      "next_step",
      "external"
    ]
  }
}
```

Then the model will make two calls in the same step: the `update()` call that replaces the structured XML, and the actual function call it wants to make.

## Notes and limitations {#limitations}

* Only a [subset of the OpenAPI schema](/api-reference/generate-content#Resource:Tool) is supported.
* **Conditional `anyOf` and `oneOf` parameter schemas:** Top-level function
  `parameters` must use `"type": "object"` and cannot be a top-level `anyOf`
  union. When you combine `"type": "object"` and `properties` with a sibling
  `anyOf` or `oneOf`, the API ignores the union branches during generation. To
  enforce conditional object schemas, place a standalone `anyOf` with
  self-contained object branches inside a nested parameter property. You can
  also split mutually exclusive actions into separate functions or validate the
  arguments in your application code. See
  [Combining schemas](/docs/structured-output#combining-schemas) for details.
* For `any` mode, very large or deeply nested schemas may be rejected.
* Supported parameter types in Python are limited.

### Simplifying complex function schemas {#simplifying-complex-schemas}

When you use `any` mode or define complex parameter schemas, the API compiles
your function declarations into a state machine that constrains token
generation. This state machine enforces limits on total states, branching
paths, and nesting depth. If the combined complexity of your tools exceeds
these limits, the API rejects the request with a `400 INVALID_ARGUMENT` error.

To fix schema rejection errors, reduce the structural depth and branching
factor of your declarations. You can simplify complex function schemas in
several ways:

* **Split large tool sets and move rules to descriptions:** Constrained
  decoding evaluates all declared tools together. Limit the number of functions
  in a single request and split monolithic functions into smaller, focused
  tools. Move complex formatting rules into field `description` properties or
  system instructions, which guide the model without expanding the grammar.
* **Flatten nested objects and bound recursion:** Replace deeply nested object
  hierarchies with flatter structures. If you use `$defs` and `$ref` for
  recursive types, make the recursive reference optional or nullable. Avoid
  recursing through required properties or arrays with `minItems` greater than
  zero.
* **Reduce branching from optional fields, enums, and unions:** Optional
  properties, `enum` values, and `anyOf` branches multiply the branching paths
  in the output grammar. Mark properties as `required` where possible and allow
  `null` values when a field can be empty. Trim large `enum` lists and simplify
  `anyOf` unions, or include the constraint in your prompt (for example, with a
  Pydantic schema) as a softer restriction.
* **Shorten property names and drop array bounds:** Property keys consume
  states proportional to their character length. Array bounds such as
  `minItems` and `maxItems` also duplicate the item schema for each counted
  position. Use concise property names, remove unused fields, and either
  include array bounds in your prompt (for example, with a Pydantic schema) as
  a softer restriction or check array lengths in your application code.
