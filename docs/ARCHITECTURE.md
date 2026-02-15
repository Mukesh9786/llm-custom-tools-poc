# Architecture Guide

## Overview

This POC demonstrates three different approaches to building custom tools for LLMs:

```
┌─────────────────────────────────────────────────────────────┐
│                        LLM (Claude)                         │
└────────────┬────────────┬───────────────┬───────────────────┘
             │            │               │
        ┌────▼────┐  ┌────▼────┐    ┌────▼──────┐
        │   MCP   │  │Function │    │  REST API │
        │ Server  │  │ Calling │    │  Endpoint │
        └────┬────┘  └────┬────┘    └────┬──────┘
             │            │               │
        ┌────▼────────────▼───────────────▼──────┐
        │        Your Application Logic           │
        └─────────────────────────────────────────┘
```

## 1. MCP (Model Context Protocol) Architecture

### What is MCP?

MCP is Anthropic's standard protocol for connecting Claude to external tools and data sources. It enables:
- Bidirectional communication
- State management
- Real-time streaming
- Tool discovery

### How It Works

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Claude     │◄──────►│  MCP Server  │◄──────►│   Your App   │
│   Desktop    │  stdio  │   (Node.js)  │   API   │   Backend    │
└──────────────┘         └──────────────┘         └──────────────┘
```

#### Flow:
1. **Tool Discovery**: Claude Desktop connects to MCP server via stdio
2. **Tool Listing**: Server sends available tools and schemas
3. **Tool Invocation**: Claude sends tool call request
4. **Execution**: Server executes tool and returns result
5. **Response**: Claude receives result and continues conversation

### MCP Server Structure

```javascript
// Tool Definition
const tools = [{
  name: "tool_name",
  description: "What it does",
  inputSchema: {
    type: "object",
    properties: { /* ... */ },
    required: [ /* ... */ ]
  }
}];

// Server Setup
const server = new Server(
  { name: "server-name", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

// Handlers
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return { tools };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  // Execute tool
  return { content: [{ type: "text", text: result }] };
});
```

### Advantages
- ✅ Deep integration with Claude Desktop
- ✅ Stateful connections
- ✅ Streaming support
- ✅ Auto-discovery of tools
- ✅ Rich error handling

### Disadvantages
- ❌ Requires Claude Desktop or specific setup
- ❌ More complex to deploy
- ❌ Limited to supported transports (stdio, SSE)

### Best For
- Desktop applications
- Tools needing persistent state
- Real-time data streams
- Deep Claude Desktop integration

---

## 2. Function Calling Architecture

### What is Function Calling?

Direct API integration where tools are defined in API requests and Claude decides when to call them.

### How It Works

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Your App   │──HTTP──►│  Claude API  │◄──call─►│  Your Tool   │
│              │◄─JSON──►│  (Anthropic) │         │  Functions   │
└──────────────┘         └──────────────┘         └──────────────┘
```

#### Flow:
1. **Define Tools**: Include tool schemas in API request
2. **User Query**: Send user message to Claude
3. **Tool Decision**: Claude decides if/which tool to call
4. **Tool Use**: Claude returns tool_use block
5. **Execute Tool**: Your code executes the tool
6. **Return Result**: Send tool result back to Claude
7. **Final Response**: Claude processes result and responds

### Implementation Pattern

```python
from anthropic import Anthropic

client = Anthropic(api_key="...")

# Define tools
tools = [{
    "name": "calculator",
    "description": "Perform calculations",
    "input_schema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string"},
            "numbers": {"type": "array"}
        }
    }
}]

# Initial request
messages = [{"role": "user", "content": "What is 2 + 2?"}]

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    tools=tools,
    messages=messages
)

# Handle tool use
if response.stop_reason == "tool_use":
    for block in response.content:
        if block.type == "tool_use":
            # Execute your tool
            result = execute_tool(block.name, block.input)
            
            # Continue conversation
            messages.append({"role": "assistant", "content": response.content})
            messages.append({
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result)
                }]
            })
            
            # Get final response
            final_response = client.messages.create(...)
```

### Advantages
- ✅ Simple to implement
- ✅ Works anywhere (web, mobile, server)
- ✅ No special setup needed
- ✅ Full control over execution
- ✅ Easy to test and debug

### Disadvantages
- ❌ Requires API key
- ❌ Stateless (must send full context)
- ❌ Manual tool execution loop
- ❌ API costs per request

### Best For
- Web applications
- Mobile apps
- Serverless functions
- Simple integrations
- Prototyping

---

## 3. REST API Architecture

### What is REST API Integration?

Standard HTTP endpoints that can be called by any client, including LLMs.

### How It Works

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Claude     │──call──►│   Wrapper    │──HTTP──►│  REST API    │
│   (via API)  │         │   Function   │◄─JSON──►│   Server     │
└──────────────┘         └──────────────┘         └──────────────┘
```

#### Flow:
1. **Deploy API**: Your REST API runs on a server
2. **Define Wrapper**: Create function calling wrapper
3. **API Call**: Wrapper calls your REST endpoint
4. **Process**: REST API processes request
5. **Return**: API returns JSON response
6. **Pass to Claude**: Wrapper returns result to Claude

### Server Structure

```javascript
import express from 'express';

const app = express();
app.use(express.json());

// Tool endpoint
app.post('/api/tools/weather', async (req, res) => {
  try {
    const { city } = req.body;
    
    // Your logic
    const weather = await fetchWeather(city);
    
    res.json({
      city,
      temperature: weather.temp,
      condition: weather.condition,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.listen(3000);
```

### Integration with Claude

```python
import requests
from anthropic import Anthropic

# Wrapper function
def weather_tool(city):
    response = requests.post(
        'http://your-api.com/api/tools/weather',
        json={'city': city}
    )
    return response.json()

# Use with Claude
tools = [{
    "name": "get_weather",
    "description": "Get weather for a city",
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string"}
        }
    }
}]

# In tool execution loop
if tool_name == "get_weather":
    result = weather_tool(tool_input["city"])
```

### Advantages
- ✅ Language agnostic
- ✅ Standard HTTP protocol
- ✅ Easy to scale
- ✅ Can be called by multiple clients
- ✅ Familiar patterns
- ✅ Easy deployment

### Disadvantages
- ❌ Network latency
- ❌ Requires hosting
- ❌ Security considerations (auth, rate limiting)
- ❌ No direct Claude integration

### Best For
- Microservices
- Existing APIs
- Multi-client scenarios
- Scalable deployments
- Team collaboration

---

## Comparison Matrix

| Feature | MCP Server | Function Calling | REST API |
|---------|-----------|------------------|----------|
| **Complexity** | High | Low | Medium |
| **Setup Time** | Long | Short | Medium |
| **Claude Integration** | Native | API-based | Wrapper needed |
| **Hosting** | Local/Server | N/A | Server required |
| **Scalability** | Medium | High | Very High |
| **State Management** | Built-in | Manual | Manual |
| **Real-time** | Yes | No | No |
| **Language** | Node.js | Any | Any |
| **Best Use Case** | Desktop apps | Quick integration | Production APIs |

---

## Choosing the Right Approach

### Use MCP Server When:
- Building tools for Claude Desktop
- Need persistent connections
- Require real-time streaming
- Want tool auto-discovery
- Building complex, stateful tools

### Use Function Calling When:
- Prototyping quickly
- Building web/mobile apps
- Want maximum flexibility
- Don't need state between calls
- Starting from scratch

### Use REST API When:
- Already have existing APIs
- Need to support multiple clients
- Want language flexibility
- Require independent scaling
- Building microservices

### Hybrid Approach
You can combine approaches:
```
MCP Server ──► REST API ──► Your Backend
    ▲
    │
Function Calling Wrapper
```

This gives you:
- Native Claude Desktop integration (MCP)
- API flexibility (REST)
- Multi-client support
- Scalable backend

---

## Security Considerations

### MCP Server
- Runs locally or on trusted server
- Stdio transport is secure
- Validate all inputs
- Limit file system access

### Function Calling
- Protect API keys
- Validate tool inputs
- Rate limit executions
- Log all tool uses

### REST API
- Implement authentication (JWT, API keys)
- Use HTTPS only
- Rate limiting
- Input validation
- CORS configuration
- Request logging

---

## Performance Optimization

### Caching
```javascript
const cache = new NodeCache({ stdTTL: 600 });

app.post('/api/tools/weather', async (req, res) => {
  const cacheKey = `weather:${req.body.city}`;
  
  const cached = cache.get(cacheKey);
  if (cached) return res.json(cached);
  
  const weather = await fetchWeather(req.body.city);
  cache.set(cacheKey, weather);
  
  res.json(weather);
});
```

### Connection Pooling
```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://...',
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

### Async Operations
```javascript
// Parallel tool execution
const results = await Promise.all([
  tool1(),
  tool2(),
  tool3()
]);
```

---

## Error Handling

### Graceful Degradation
```python
def execute_tool(name, args):
    try:
        return tool_functions[name](args)
    except KeyError:
        return {"error": f"Tool {name} not found"}
    except Exception as e:
        logger.error(f"Tool execution failed: {e}")
        return {"error": "Tool execution failed", "details": str(e)}
```

### Retry Logic
```javascript
async function callWithRetry(fn, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn();
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await sleep(1000 * Math.pow(2, i));
    }
  }
}
```

---

## Testing Strategy

### Unit Tests
```python
def test_calculator():
    result = calculator_tool("add", [1, 2, 3])
    assert result["result"] == 6
```

### Integration Tests
```javascript
describe('Weather API', () => {
  it('should return weather data', async () => {
    const response = await fetch('/api/tools/weather', {
      method: 'POST',
      body: JSON.stringify({ city: 'Tokyo' })
    });
    
    const data = await response.json();
    expect(data.city).toBe('Tokyo');
    expect(data.temperature).toBeDefined();
  });
});
```

### End-to-End Tests
```python
def test_claude_integration():
    manager = FunctionToolsManager()
    response = manager.chat_with_tools("What's 2+2?")
    assert "4" in response
```

---

For implementation details, see the code in each directory:
- `/mcp-server` - MCP implementation
- `/function-tools` - Function calling implementation
- `/rest-api-tools` - REST API implementation
