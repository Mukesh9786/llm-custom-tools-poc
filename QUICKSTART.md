# Quick Start Guide

Get your custom LLM tools up and running in 5 minutes!

## Prerequisites

- Node.js 18+ installed
- Python 3.10+ installed
- Git installed
- (Optional) Anthropic API key for testing with Claude

## Step 1: Clone and Setup (2 minutes)

```bash
# Clone the repository
git clone https://github.com/Mukesh9786/llm-custom-tools-poc.git
cd llm-custom-tools-poc

# Install MCP Server dependencies
cd mcp-server
npm install
cd ..

# Install Python dependencies
cd function-tools
pip install -r requirements.txt
cd ..

# Install REST API dependencies
cd rest-api-tools
npm install
cd ..
```

## Step 2: Test Your First Tool (1 minute)

### Option A: Test Python Function Tools (No API key needed)

```bash
cd function-tools
python tools.py
```

You should see example outputs demonstrating:
- Calculator operations
- Text analysis
- Time utilities

### Option B: Test REST API Server

```bash
cd rest-api-tools
npm start
```

In another terminal:
```bash
# Test weather tool
curl -X POST http://localhost:3000/api/tools/weather \
  -H "Content-Type: application/json" \
  -d '{"city": "Tokyo", "units": "celsius"}'
```

## Step 3: Integrate with Claude (2 minutes)

### For MCP Server (Claude Desktop)

1. Find your Claude Desktop config:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add your MCP server:
```json
{
  "mcpServers": {
    "custom-tools": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/TO/llm-custom-tools-poc/mcp-server/index.js"]
    }
  }
}
```

3. Restart Claude Desktop

4. Try asking: "What's the weather in Paris?" or "Calculate metrics for these numbers: 100, 200, 300"

### For API Integration (Requires API Key)

Create a `.env` file:
```bash
ANTHROPIC_API_KEY=your_api_key_here
```

Test with Python:
```python
from function_tools.tools import FunctionToolsManager
import os

manager = FunctionToolsManager(api_key=os.getenv("ANTHROPIC_API_KEY"))
response = manager.chat_with_tools("Calculate the mean of 10, 20, 30, 40, 50")
print(response)
```

## What's Next?

### Create Your First Custom Tool

**1. Add to MCP Server** (`mcp-server/index.js`):

```javascript
// Add to TOOLS array
{
  name: "my_custom_tool",
  description: "What your tool does",
  inputSchema: {
    type: "object",
    properties: {
      input: { type: "string", description: "Input parameter" }
    },
    required: ["input"]
  }
}

// Add implementation
async function myCustomTool(args) {
  const { input } = args;
  // Your logic here
  return {
    content: [{
      type: "text",
      text: `Processed: ${input}`
    }]
  };
}

// Add to switch statement in CallToolRequestSchema handler
case "my_custom_tool":
  return await myCustomTool(args);
```

**2. Or Add to Python Function Tools** (`function-tools/tools.py`):

```python
# Add to _define_tools method
{
    "name": "my_python_tool",
    "description": "My custom Python tool",
    "input_schema": {
        "type": "object",
        "properties": {
            "input": {"type": "string"}
        },
        "required": ["input"]
    }
}

# Add method
def my_python_tool(self, input: str) -> dict:
    # Your logic here
    return {"result": f"Processed: {input}"}

# Add to execute_tool method
elif tool_name == "my_python_tool":
    return self.my_python_tool(**tool_input)
```

**3. Or Add REST API Endpoint** (`rest-api-tools/server.js`):

```javascript
app.post('/api/tools/my-tool', async (req, res) => {
  try {
    const { input } = req.body;
    
    // Your logic here
    const result = processInput(input);
    
    res.json({
      result,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});
```

## Common Use Cases

### 1. Database Integration
Add a tool that queries your actual database:

```python
def database_tool(self, query: str) -> dict:
    import sqlite3
    conn = sqlite3.connect('your_database.db')
    cursor = conn.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    return {"results": results}
```

### 2. External API Integration
Call third-party services:

```javascript
async function externalApiTool(args) {
  const response = await fetch('https://api.example.com/data', {
    method: 'POST',
    body: JSON.stringify(args)
  });
  return await response.json();
}
```

### 3. File Processing
Process uploaded files:

```python
def file_processor(self, file_path: str, operation: str) -> dict:
    with open(file_path, 'r') as f:
        content = f.read()
    
    if operation == "summarize":
        # Process content
        return {"summary": "..."}
```

## Debugging Tips

### Check MCP Server Logs
```bash
# Claude Desktop logs location:
# macOS: ~/Library/Logs/Claude/
# Windows: %APPDATA%\Claude\logs\
```

### Test Tools Independently
```bash
# Test Python tools without Claude
python function-tools/tools.py

# Test REST API
curl http://localhost:3000/health
```

### Enable Verbose Logging
```javascript
// In MCP server
console.error("Tool called:", name, args);
```

## Getting Help

- 📖 Read the full documentation in `/docs`
- 💡 Check `/examples/USAGE.md` for more examples
- 🐛 Report issues on GitHub
- 💬 Join discussions in GitHub Discussions

## Next Steps

1. ✅ Read the full [README.md](../README.md)
2. ✅ Explore [USAGE.md](./USAGE.md) for detailed examples
3. ✅ Check out [Architecture Guide](../docs/ARCHITECTURE.md)
4. ✅ Build your first custom tool!

---

**Ready to build?** Start by modifying the example tools to fit your needs!
