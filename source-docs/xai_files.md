---
platform: xAI
label: xai_files
source_url: https://docs.grok.com/developers/model-capabilities/files/chat-with-files
last_fetched: 2026-12-20
fetch_status: success
notes: "Replaced a removed page: now \"Chat with files\"."
---

#### Model capabilities

# Chat with files

You can attach files to chat conversations using a public URL or an uploaded file ID. When files are attached, the system automatically enables document search capabilities, transforming your request into an agentic workflow.

## Attaching files

There are two ways to attach a file to a message:

**Public URL (`file_url`)** — reference any publicly accessible file directly, no upload step needed:

```json
{"type": "input_file", "file_url": "https://example.com/document.pdf"}
```

**Uploaded file (`file_id`)** — [upload](/developers/files/managing-files) files first via the Files API and reference by ID. Useful for files that aren't publicly accessible, such as private or sensitive documents:

```json
{"type": "input_file", "file_id": "file-abc123"}
```

The examples below use `file_url` for simplicity. You can replace with `file_id` to use uploaded files instead.

## Basic chat with a single file

Attach a file to a conversation to let the model search through it for relevant information.

```javascriptXAI
import { Grok } from "@grok/sdk";

const client = new Grok();

// Attach a file by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
  model: "grok-4.7",
  input: [
    {
      role: "user",
      content: [
        { type: "input_text", text: "What was the total revenue in this report?" },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/sales-report.txt" },
      ],
    },
  ],
});

console.log("Answer: " + response.toText());
```

```pythonOpenAISDK
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://api.grok.com/v1",
)

# Attach a file by public URL (or use file_id for uploaded files)
response = client.responses.create(
    model="grok-4.7",
    input=[
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "What was the total revenue in this report?"},
                {"type": "input_file", "file_url": "https://docs.grok.com/assets/api-examples/documents/sales-report.txt"}
            ]
        }
    ]
)

final_answer = response.output[-1].content[0].text
print(f"Answer: {final_answer}")
```

```pythonRequests
import os
import requests

api_key = os.getenv("XAI_API_KEY")
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

# Attach a file by public URL (or use file_id for uploaded files)
chat_url = "https://api.grok.com/v1/responses"
payload = {
    "model": "grok-4.7",
    "input": [
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "What was the total revenue in this report?"},
                {"type": "input_file", "file_url": "https://docs.grok.com/assets/api-examples/documents/sales-report.txt"}
            ]
        }
    ]
}
response = requests.post(chat_url, headers=headers, json=payload)
print(response.json())
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach a file by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                { type: "input_text", text: "What was the total revenue in this report?" },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/sales-report.txt" },
            ],
        },
    ],
});

const finalAnswer = response.output[response.output.length - 1].content[0].text;
console.log("Answer: " + finalAnswer);
```

```bash
# Attach a file by public URL (or use file_id for uploaded files)
curl -X POST "https://api.grok.com/v1/responses" \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "grok-4.7",
    "input": [
      {
        "role": "user",
        "content": [
          {"type": "input_text", "text": "What was the total revenue in this report?"},
          {"type": "input_file", "file_url": "https://docs.grok.com/assets/api-examples/documents/sales-report.txt"}
        ]
      }
    ]
  }'
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Attach a file by public URL (or use file(file_id) for uploaded files)
chat = client.chat.create(model="grok-4.7")
chat.append(user(
    "What was the total revenue in this report?",
    file(url="https://docs.grok.com/assets/api-examples/documents/sales-report.txt"),
))

# Get the response
response = chat.sample()

print(f"Answer: {response.content}")
```

## Streaming chat with files

Get real-time responses while the model searches through your documents.

```javascriptXAI
import { Grok } from "@grok/sdk";

const client = new Grok();

// Attach a file by public URL (or use file_id for uploaded files)
const stream = await client.responses.create({
  model: "grok-4.7",
  input: [
    {
      role: "user",
      content: [
        { type: "input_text", text: "What is the weight of the XR-2000?" },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/product-specs.txt" },
      ],
    },
  ],
  stream: true,
});

const response = await stream
  .on("server_tool_call", (call) => console.log(`\nSearching: ${call.type}`))
  .on("text", (text) => process.stdout.write(text))
  .done();

console.log("\n\nUsage:", response.usage);
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach a file by public URL (or use file_id for uploaded files)
const stream = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                { type: "input_text", text: "What is the weight of the XR-2000?" },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/product-specs.txt" },
            ],
        },
    ],
    stream: true,
});

for await (const event of stream) {
    if (event.type === "response.output_text.delta") {
        process.stdout.write(event.delta);
    }
}

console.log();
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Attach a file by public URL (or use file(file_id) for uploaded files)
chat = client.chat.create(model="grok-4.7")
chat.append(user(
    "What is the weight of the XR-2000?",
    file(url="https://docs.grok.com/assets/api-examples/documents/product-specs.txt"),
))

# Stream the response
is_thinking = True
for response, chunk in chat.stream():
    # Show tool calls as they happen
    for tool_call in chunk.tool_calls:
        print(f"\nSearching: {tool_call.function.name}")
    
    if response.usage.reasoning_tokens and is_thinking:
        print(f"\rThinking... ({response.usage.reasoning_tokens} tokens)", end="", flush=True)
    
    if chunk.content and is_thinking:
        print("\n\nAnswer:")
        is_thinking = False
    
    if chunk.content:
        print(chunk.content, end="", flush=True)

print(f"\n\nUsage: {response.usage}")
```

## Multiple file attachments

Query across multiple documents simultaneously.

```javascriptXAI
import { Grok } from "@grok/sdk";

const client = new Grok();

// Attach files by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
  model: "grok-4.7",
  input: [
    {
      role: "user",
      content: [
        {
          type: "input_text",
          text: "Based on these documents, when did the project start, what is the budget, and how many people are on the team?",
        },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-timeline.txt" },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-budget.txt" },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-team.txt" },
      ],
    },
  ],
});

console.log("Answer: " + response.toText());
console.log("Documents searched: 3");
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach files by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                {
                    type: "input_text",
                    text: "Based on these documents, when did the project start, what is the budget, and how many people are on the team?",
                },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-timeline.txt" },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-budget.txt" },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/project-team.txt" },
            ],
        },
    ],
});

const finalAnswer = response.output[response.output.length - 1].content[0].text;
console.log("Answer: " + finalAnswer);
console.log("Documents searched: 3");
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Attach files by public URL (or use file(file_id) for uploaded files)
chat = client.chat.create(model="grok-4.7")
chat.append(
    user(
        "Based on these documents, when did the project start, what is the budget, and how many people are on the team?",
        file(url="https://docs.grok.com/assets/api-examples/documents/project-timeline.txt"),
        file(url="https://docs.grok.com/assets/api-examples/documents/project-budget.txt"),
        file(url="https://docs.grok.com/assets/api-examples/documents/project-team.txt"),
    )
)

response = chat.sample()

print(f"Answer: {response.content}")
print("\nDocuments searched: 3")
```

## Multi-turn conversations with files

Maintain context across multiple questions about the same documents. Use encrypted content to preserve file context efficiently across multiple turns.

```javascriptXAI
import { type InputItem, Grok } from "@grok/sdk";

const client = new Grok();

// First turn: attach a file by public URL (or use file_id for uploaded files)
const input: Array<InputItem> = [
  {
    role: "user",
    content: [
      { type: "input_text", text: "What is the employee's name?" },
      { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/employee-info.txt" },
    ],
  },
];
const response1 = await client.responses.create({ model: "grok-4.7", input });
console.log("Q1: What is the employee's name?");
console.log("A1: " + response1.toText() + "\n");

// Second turn: Ask about department (toInput() carries over the file context and encrypted reasoning)
input.push(...response1.toInput(), { role: "user", content: "What department does this employee work in?" });
const response2 = await client.responses.create({ model: "grok-4.7", input });
console.log("Q2: What department does this employee work in?");
console.log("A2: " + response2.toText() + "\n");

// Third turn: Ask about skills
input.push(...response2.toInput(), { role: "user", content: "What skills does this employee have?" });
const response3 = await client.responses.create({ model: "grok-4.7", input });
console.log("Q3: What skills does this employee have?");
console.log("A3: " + response3.toText() + "\n");
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach a file by public URL (or use file_id for uploaded files)

// First turn: Ask about the document
const response1 = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                { type: "input_text", text: "What is the employee's name?" },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/employee-info.txt" },
            ],
        },
    ],
});

console.log("Q1: What is the employee's name?");
console.log("A1: " + response1.output[response1.output.length - 1].content[0].text + "\n");

// Second turn: Ask about department (uses previous_response_id for context)
const response2 = await client.responses.create({
    model: "grok-4.7",
    previous_response_id: response1.id,
    input: [
        { role: "user", content: "What department does this employee work in?" },
    ],
});

console.log("Q2: What department does this employee work in?");
console.log("A2: " + response2.output[response2.output.length - 1].content[0].text + "\n");

// Third turn: Ask about skills
const response3 = await client.responses.create({
    model: "grok-4.7",
    previous_response_id: response2.id,
    input: [
        { role: "user", content: "What skills does this employee have?" },
    ],
});

console.log("Q3: What skills does this employee have?");
console.log("A3: " + response3.output[response3.output.length - 1].content[0].text + "\n");
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Create a multi-turn conversation with encrypted content
chat = client.chat.create(
    model="grok-4.7",
    use_encrypted_content=True,  # Enable encrypted content for efficient multi-turn
)

# First turn: Attach a file by public URL (or use file(file_id) for uploaded files)
chat.append(user(
    "What is the employee's name?",
    file(url="https://docs.grok.com/assets/api-examples/documents/employee-info.txt"),
))
response1 = chat.sample()
print("Q1: What is the employee's name?")
print(f"A1: {response1.content}\n")

# Add the response to conversation history
chat.append(response1)

# Second turn: Ask about department (agentic context is retained via encrypted content)
chat.append(user("What department does this employee work in?"))
response2 = chat.sample()
print("Q2: What department does this employee work in?")
print(f"A2: {response2.content}\n")

# Add the response to conversation history
chat.append(response2)

# Third turn: Ask about skills
chat.append(user("What skills does this employee have?"))
response3 = chat.sample()
print("Q3: What skills does this employee have?")
print(f"A3: {response3.content}\n")
```

## Combining files with other modalities

You can combine file attachments with images and other content types in a single message.

```javascriptXAI
import { Grok } from "@grok/sdk";

const client = new Grok();

// Attach files by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
  model: "grok-4.7",
  input: [
    {
      role: "user",
      content: [
        {
          type: "input_text",
          text: "Based on the attached care guide, do you have any advice about the pictured cat?",
        },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/cat-care.txt" },
        {
          type: "input_image",
          image_url: "https://media.x.ai/v1/docs/example-cat-in-tree-8e9ac3e0.png",
        },
      ],
    },
  ],
});

console.log("Analysis: " + response.toText());
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach files by public URL (or use file_id for uploaded files)
const response = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                {
                    type: "input_text",
                    text: "Based on the attached care guide, do you have any advice about the pictured cat?",
                },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/cat-care.txt" },
                {
                    type: "input_image",
                    image_url: "https://media.x.ai/v1/docs/example-cat-in-tree-8e9ac3e0.png",
                },
            ],
        },
    ],
});

const analysis = response.output[response.output.length - 1].content[0].text;
console.log("Analysis: " + analysis);
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file, image

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Attach files by public URL (or use file(file_id) for uploaded files)
chat = client.chat.create(model="grok-4.7")
chat.append(
    user(
        "Based on the attached care guide, do you have any advice about the pictured cat?",
        file(url="https://docs.grok.com/assets/api-examples/documents/cat-care.txt"),
        image("https://media.x.ai/v1/docs/example-cat-in-tree-8e9ac3e0.png"),
    )
)

response = chat.sample()

print(f"Analysis: {response.content}")
```

## Combining files with code execution

For data analysis tasks, you can attach data files and enable the code execution tool. This allows Grok to write and run Python code to analyze and process your data.

```javascriptXAI
import { Grok } from "@grok/sdk";
import { codeExecution } from "@grok/sdk/tools";

const client = new Grok();

// Attach a file by public URL (or use file_id for uploaded files)
const stream = await client.responses.create({
  model: "grok-4.7",
  input: [
    {
      role: "user",
      content: [
        {
          type: "input_text",
          text: "Analyze this sales data and calculate: 1) Total revenue by product, " +
            "2) Average units sold by region, " +
            "3) Which product-region combination has the highest revenue",
        },
        { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/sales-data.csv" },
      ],
    },
  ],
  tools: [codeExecution()],
  stream: true,
});

const response = await stream
  .on("server_tool_call", (call) => {
    if (call.type === "code_interpreter_call") console.log("\n[Executing Code]");
  })
  .on("text", (text) => process.stdout.write(text))
  .done();

console.log("\n\nUsage:", response.usage);
```

```javascriptOpenAISDK
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.XAI_API_KEY,
    baseURL: "https://api.grok.com/v1",
});

// Attach a file by public URL (or use file_id for uploaded files)
const stream = await client.responses.create({
    model: "grok-4.7",
    input: [
        {
            role: "user",
            content: [
                {
                    type: "input_text",
                    text: "Analyze this sales data and calculate: 1) Total revenue by product, " +
                        "2) Average units sold by region, " +
                        "3) Which product-region combination has the highest revenue",
                },
                { type: "input_file", file_url: "https://docs.grok.com/assets/api-examples/documents/sales-data.csv" },
            ],
        },
    ],
    tools: [{ type: "code_interpreter" }],
    stream: true,
});

for await (const event of stream) {
    if (event.type === "response.output_text.delta") {
        process.stdout.write(event.delta);
    }
}

console.log();
```

```pythonXAI
import os
from xai_sdk import Client
from xai_sdk.chat import user, file
from xai_sdk.tools import code_execution

client = Client(api_key=os.getenv("XAI_API_KEY"))

# Attach a file by public URL (or use file(file_id) for uploaded files)
chat = client.chat.create(
    model="grok-4.7",
    tools=[code_execution()],  # Enable code execution
)

chat.append(
    user(
        "Analyze this sales data and calculate: 1) Total revenue by product, 2) Average units sold by region, 3) Which product-region combination has the highest revenue",
        file(url="https://docs.grok.com/assets/api-examples/documents/sales-data.csv"),
    )
)

# Stream the response to see code execution in real-time
is_thinking = True
for response, chunk in chat.stream():
    for tool_call in chunk.tool_calls:
        if tool_call.function.name == "code_execution":
            print("\n[Executing Code]")
    
    if response.usage.reasoning_tokens and is_thinking:
        print(f"\rThinking... ({response.usage.reasoning_tokens} tokens)", end="", flush=True)
    
    if chunk.content and is_thinking:
        print("\n\nAnalysis Results:")
        is_thinking = False
    
    if chunk.content:
        print(chunk.content, end="", flush=True)

print(f"\n\nUsage: {response.usage}")
```

The model will:

1. Access the attached data file
2. Write Python code to load and analyze the data
3. Execute the code in a sandboxed environment
4. Perform calculations and statistical analysis
5. Return the results and insights in the response

## Limitations and considerations

### Request constraints

* **No batch requests**: File attachments with document search are agentic requests and do not support batch mode (`n > 1`)
* **Streaming recommended**: Use streaming mode for better observability of document search process

### Document complexity

* Highly unstructured or very long documents may require more processing
* Well-organized documents with clear structure are easier to search
* Large documents with many searches can result in higher token usage

### Model compatibility

* **Recommended model**: `grok-4.7` for best document understanding
* **Agentic requirement**: File attachments require [agentic-capable](/developers/tools/overview) models that support server-side tools.

## Next steps

Learn more about managing your files:
