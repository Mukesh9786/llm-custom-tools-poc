# Usage Examples

This document provides practical examples of using the custom LLM tools.

## Table of Contents
1. [MCP Server Usage](#mcp-server-usage)
2. [Function Calling Examples](#function-calling-examples)
3. [REST API Examples](#rest-api-examples)
4. [Integration Patterns](#integration-patterns)

---

## MCP Server Usage

### Setup in Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "custom-tools": {
      "command": "node",
      "args": ["/absolute/path/to/llm-custom-tools-poc/mcp-server/index.js"]
    }
  }
}
```

### Example Conversations

**Example 1: Weather Lookup**
```
User: What's the weather like in Tokyo?
Claude: [Calls weather_lookup tool with city="Tokyo"]
Response: The current weather in Tokyo is 22°C, partly cloudy with 65% humidity...
```

**Example 2: Database Query**
```
User: Show me the top 3 products by sales
Claude: [Calls database_query tool]
Query: SELECT * FROM products ORDER BY sales DESC LIMIT 3
Response: Here are the top 3 products:
1. Product B - 2,300 sales (South region)
2. Product C - 1,800 sales (East region)
3. Product A - 1,500 sales (North region)
```

**Example 3: Calculate Metrics**
```
User: Calculate the average revenue growth from this data: [1000, 1200, 1500, 1800, 2100]
Claude: [Calls calculate_metrics tool]
Result: The revenue shows strong growth with an average growth rate of 18.7% per period.
```

---

## Function Calling Examples

### Example 1: Using with Claude API

```python
from function_tools.tools import FunctionToolsManager

# Initialize
manager = FunctionToolsManager(api_key="your-api-key")

# Ask Claude to use tools
response = manager.chat_with_tools(
    "Calculate the mean and standard deviation of these numbers: 10, 20, 30, 40, 50"
)
print(response)
```

**Output:**
```
The mean of the numbers is 30, and the standard deviation is 14.14.
```

### Example 2: Text Analysis

```python
manager = FunctionToolsManager()

response = manager.chat_with_tools(
    """Analyze this text: 
    'Machine learning is transforming industries. 
     Artificial intelligence enables new possibilities. 
     Data science drives insights.'
    
    Tell me the word count, sentence count, and top keywords."""
)
```

**Output:**
```
The text contains:
- 14 words
- 3 sentences
- Top keywords: machine (1), learning (1), transforming (1), industries (1)
Average words per sentence: 4.67 (simple complexity)
```

### Example 3: Data Transformation

```python
# Convert JSON to CSV
json_data = '''[
    {"name": "Alice", "age": 30, "city": "NYC"},
    {"name": "Bob", "age": 25, "city": "LA"}
]'''

response = manager.chat_with_tools(
    f"Convert this JSON data to CSV format: {json_data}"
)
```

**Output:**
```csv
name,age,city
Alice,30,NYC
Bob,25,LA
```

---

## REST API Examples

### Example 1: Weather Tool (cURL)

```bash
curl -X POST http://localhost:3000/api/tools/weather \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Paris",
    "units": "celsius"
  }'
```

**Response:**
```json
{
  "city": "Paris",
  "temperature": 22,
  "units": "celsius",
  "condition": "Partly Cloudy",
  "humidity": 65,
  "wind_speed": 12,
  "forecast": [
    {"day": "Tomorrow", "temp": 24, "condition": "Sunny"},
    {"day": "Day After", "temp": 20, "condition": "Rainy"}
  ],
  "timestamp": "2024-02-15T10:30:00Z"
}
```

### Example 2: Text Processing (JavaScript)

```javascript
const response = await fetch('http://localhost:3000/api/tools/text-process', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: "hello world",
    operations: ["uppercase", "reverse"]
  })
});

const result = await response.json();
console.log(result);
```

**Output:**
```json
{
  "original_text": "hello world",
  "processed_text": "DLROW OLLEH",
  "operations": ["uppercase", "reverse"],
  "timestamp": "2024-02-15T10:35:00Z"
}
```

### Example 3: Data Aggregation (Python)

```python
import requests

data = [10, 20, 30, 40, 50]
response = requests.post(
    'http://localhost:3000/api/tools/data-aggregate',
    json={
        'data': data,
        'operations': ['sum', 'average', 'median', 'std_dev']
    }
)

print(response.json())
```

**Output:**
```json
{
  "data_points": 5,
  "results": {
    "sum": 150,
    "average": 30,
    "median": 30,
    "std_dev": 14.142135623730951
  },
  "timestamp": "2024-02-15T10:40:00Z"
}
```

---

## Integration Patterns

### Pattern 1: Claude API with Custom REST Tools

```python
from anthropic import Anthropic
import requests

client = Anthropic(api_key="your-key")

# Define tool that calls your REST API
tools = [{
    "name": "get_weather",
    "description": "Get weather for a city",
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string"}
        },
        "required": ["city"]
    }
}]

# Chat with Claude
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    tools=tools,
    messages=[{"role": "user", "content": "What's the weather in London?"}]
)

# Handle tool use
if response.stop_reason == "tool_use":
    for block in response.content:
        if block.type == "tool_use":
            # Call your REST API
            weather = requests.post(
                'http://localhost:3000/api/tools/weather',
                json={"city": block.input["city"]}
            ).json()
            
            # Return result to Claude
            # ... continue conversation
```

### Pattern 2: Webhook Integration

```javascript
// Register webhook handler
app.post('/my-webhook', async (req, res) => {
  const data = req.body;
  
  // Forward to LLM tools API
  const result = await fetch('http://localhost:3000/api/webhooks/custom-webhook', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  
  res.json({ success: true });
});
```

### Pattern 3: MCP + REST Hybrid

```typescript
// MCP server that calls REST APIs
async function handleToolCall(name, args) {
  if (name === "external_tool") {
    // Call your REST API from MCP server
    const response = await fetch('http://localhost:3000/api/tools/weather', {
      method: 'POST',
      body: JSON.stringify(args)
    });
    
    return await response.json();
  }
}
```

---

## Best Practices

### 1. Error Handling

```python
try:
    result = manager.execute_tool("calculator", {"operation": "divide", "numbers": [10, 0]})
except Exception as e:
    print(f"Tool execution failed: {e}")
```

### 2. Rate Limiting

```javascript
// Implement exponential backoff
async function callToolWithRetry(tool, args, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await callTool(tool, args);
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await sleep(Math.pow(2, i) * 1000);
    }
  }
}
```

### 3. Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_weather(city):
    return fetch_weather(city)
```

### 4. Input Validation

```typescript
function validateToolInput(schema, input) {
  // Validate against schema
  const required = schema.required || [];
  for (const field of required) {
    if (!(field in input)) {
      throw new Error(`Missing required field: ${field}`);
    }
  }
  return true;
}
```

---

## Testing Your Tools

### Unit Testing

```python
import pytest
from tools import FunctionToolsManager

def test_calculator():
    manager = FunctionToolsManager()
    result = manager.advanced_calculator("add", [1, 2, 3])
    assert result["result"] == 6

def test_text_analyzer():
    manager = FunctionToolsManager()
    result = manager.text_analyzer("Hello world", ["word_count"])
    assert result["analysis_results"]["word_count"] == 2
```

### Integration Testing

```bash
# Start your server
npm run dev

# Test endpoint
curl -X POST http://localhost:3000/api/tools/weather \
  -H "Content-Type: application/json" \
  -d '{"city": "TestCity"}' | jq .
```

---

## Troubleshooting

### Common Issues

1. **MCP Server Not Connecting**
   - Check the path in `claude_desktop_config.json`
   - Ensure Node.js dependencies are installed
   - Check Claude Desktop logs

2. **API Rate Limits**
   - Implement request throttling
   - Use caching for repeated requests
   - Consider API key rotation

3. **Tool Execution Timeouts**
   - Set appropriate timeout values
   - Implement async operations
   - Use streaming for long-running tasks

---

For more examples, check the `/examples` directory in the repository.
