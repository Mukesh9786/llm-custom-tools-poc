# LLM Custom Tools POC

A proof of concept for creating custom tools/plugins for Large Language Models like Claude, similar to Claude Code plugins.

## Overview

This project demonstrates how to build custom tools that can be integrated with LLMs using:
- **MCP (Model Context Protocol)** - Anthropic's standard for tool integration
- **Function Calling** - Direct API integration pattern
- **RESTful APIs** - HTTP-based tool endpoints

## Project Structure

```
llm-custom-tools-poc/
├── mcp-server/           # MCP Server implementation
├── function-tools/       # Direct function calling tools
├── rest-api-tools/       # REST API based tools
├── examples/             # Usage examples
├── docs/                 # Documentation
└── tests/                # Test suite
```

## Features

### 1. MCP Server Tools
- Weather information tool
- Database query tool
- File system operations
- Custom business logic tools

### 2. Function Calling Tools
- Calculator with advanced operations
- Data transformation utilities
- Text analysis tools

### 3. REST API Tools
- External API integration examples
- Webhook handlers
- Rate limiting and caching

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/Mukesh9786/llm-custom-tools-poc.git
cd llm-custom-tools-poc

# Install MCP server dependencies
cd mcp-server
npm install

# Install Python tools
cd ../function-tools
pip install -r requirements.txt

# Install REST API dependencies
cd ../rest-api-tools
npm install
```

### Running the Examples

#### 1. Start MCP Server
```bash
cd mcp-server
npm start
```

#### 2. Test Function Tools
```bash
cd function-tools
python test_tools.py
```

#### 3. Start REST API Server
```bash
cd rest-api-tools
npm run dev
```

## Creating Your Own Tools

### MCP Tool Template

```typescript
import { Server } from "@modelcontextprotocol/sdk/server/index.js";

// Define your tool
const tools = [{
  name: "my_custom_tool",
  description: "What your tool does",
  inputSchema: {
    type: "object",
    properties: {
      param1: { type: "string", description: "First parameter" }
    },
    required: ["param1"]
  }
}];

// Implement tool logic
async function handleToolCall(name, args) {
  if (name === "my_custom_tool") {
    // Your implementation here
    return { result: "success" };
  }
}
```

### Function Calling Tool Template

```python
from anthropic import Anthropic

def define_tool():
    return {
        "name": "my_function_tool",
        "description": "Tool description",
        "input_schema": {
            "type": "object",
            "properties": {
                "input": {"type": "string"}
            },
            "required": ["input"]
        }
    }

def execute_tool(tool_input):
    # Your logic here
    return {"status": "complete", "data": "result"}
```

## Architecture

### MCP (Model Context Protocol)
- **Server-Side**: Tools run as persistent services
- **Bidirectional**: LLM can call tools and receive responses
- **Streaming**: Supports real-time data streams
- **State Management**: Tools can maintain state across calls

### Function Calling
- **Stateless**: Each call is independent
- **Synchronous**: Direct request-response
- **Simple**: Easiest to implement
- **API-Based**: Works through Claude API

### REST API
- **Standard HTTP**: Works with any HTTP client
- **Language Agnostic**: Can be in any language
- **Scalable**: Easy to deploy and scale
- **Familiar**: Standard web patterns

## Example Use Cases

1. **Database Query Tool**: Query your database using natural language
2. **Code Execution Tool**: Run code snippets safely
3. **File Processing Tool**: Process and transform files
4. **API Integration Tool**: Connect to third-party services
5. **Custom Business Logic**: Implement domain-specific operations

## Configuration

### Claude Desktop Integration (MCP)

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "custom-tools": {
      "command": "node",
      "args": ["/path/to/llm-custom-tools-poc/mcp-server/index.js"]
    }
  }
}
```

### API Integration

```python
from anthropic import Anthropic

client = Anthropic(api_key="your-key")

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    tools=[your_tool_definition],
    messages=[{"role": "user", "content": "Use my tool"}]
)
```

## Testing

```bash
# Run all tests
npm test

# Test specific tool
npm test -- --grep "weather tool"

# Python tests
pytest tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add your tool implementation
4. Write tests
5. Submit a pull request

## Resources

- [Anthropic MCP Documentation](https://docs.anthropic.com/en/docs/build-with-claude/mcp)
- [Claude API Reference](https://docs.anthropic.com/en/api)
- [Function Calling Guide](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)

## License

MIT License - See LICENSE file for details

## Support

- GitHub Issues: Report bugs or request features
- Discussions: Ask questions and share ideas
- Email: mukesh9786@example.com

## Roadmap

- [ ] Add more example tools
- [ ] Create tool testing framework
- [ ] Build tool marketplace
- [ ] Add authentication/authorization
- [ ] Implement tool versioning
- [ ] Create visual tool builder
