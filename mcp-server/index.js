#!/usr/bin/env node

/**
 * MCP Server Example - Custom Tools POC
 * This demonstrates how to create custom tools using Model Context Protocol
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

// Tool definitions
const TOOLS = [
  {
    name: "weather_lookup",
    description: "Get current weather information for a city",
    inputSchema: {
      type: "object",
      properties: {
        city: {
          type: "string",
          description: "The city name (e.g., 'London', 'New York')",
        },
        units: {
          type: "string",
          enum: ["celsius", "fahrenheit"],
          description: "Temperature units",
          default: "celsius",
        },
      },
      required: ["city"],
    },
  },
  {
    name: "database_query",
    description: "Execute a safe read-only database query",
    inputSchema: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "SQL query to execute (SELECT only)",
        },
        database: {
          type: "string",
          description: "Database name",
          default: "main",
        },
      },
      required: ["query"],
    },
  },
  {
    name: "calculate_metrics",
    description: "Calculate business metrics from provided data",
    inputSchema: {
      type: "object",
      properties: {
        metric_type: {
          type: "string",
          enum: ["revenue", "growth", "conversion", "retention"],
          description: "Type of metric to calculate",
        },
        data: {
          type: "array",
          items: { type: "number" },
          description: "Array of numerical data points",
        },
        period: {
          type: "string",
          description: "Time period (e.g., 'monthly', 'quarterly')",
          default: "monthly",
        },
      },
      required: ["metric_type", "data"],
    },
  },
  {
    name: "file_analyzer",
    description: "Analyze file content and extract insights",
    inputSchema: {
      type: "object",
      properties: {
        file_path: {
          type: "string",
          description: "Path to the file to analyze",
        },
        analysis_type: {
          type: "string",
          enum: ["summary", "keywords", "sentiment", "structure"],
          description: "Type of analysis to perform",
        },
      },
      required: ["file_path", "analysis_type"],
    },
  },
];

// Tool implementation functions
async function weatherLookup(args) {
  const { city, units = "celsius" } = args;
  
  // Simulate API call (in production, call real weather API)
  const mockWeather = {
    city,
    temperature: units === "celsius" ? 22 : 72,
    units,
    condition: "Partly Cloudy",
    humidity: 65,
    wind_speed: 12,
    timestamp: new Date().toISOString(),
  };

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(mockWeather, null, 2),
      },
    ],
  };
}

async function databaseQuery(args) {
  const { query, database = "main" } = args;

  // Validate it's a SELECT query
  if (!query.trim().toLowerCase().startsWith("select")) {
    throw new Error("Only SELECT queries are allowed");
  }

  // Simulate database query (in production, use real database connection)
  const mockResults = [
    { id: 1, name: "Product A", sales: 1500, region: "North" },
    { id: 2, name: "Product B", sales: 2300, region: "South" },
    { id: 3, name: "Product C", sales: 1800, region: "East" },
  ];

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(
          {
            database,
            query,
            rows: mockResults,
            row_count: mockResults.length,
          },
          null,
          2
        ),
      },
    ],
  };
}

async function calculateMetrics(args) {
  const { metric_type, data, period = "monthly" } = args;

  let result = {};

  switch (metric_type) {
    case "revenue":
      result = {
        total: data.reduce((sum, val) => sum + val, 0),
        average: data.reduce((sum, val) => sum + val, 0) / data.length,
        max: Math.max(...data),
        min: Math.min(...data),
      };
      break;

    case "growth":
      const growthRates = [];
      for (let i = 1; i < data.length; i++) {
        const rate = ((data[i] - data[i - 1]) / data[i - 1]) * 100;
        growthRates.push(rate.toFixed(2));
      }
      result = {
        growth_rates: growthRates,
        average_growth:
          growthRates.reduce((sum, val) => sum + parseFloat(val), 0) /
          growthRates.length,
      };
      break;

    case "conversion":
      result = {
        conversion_rate: ((data[1] / data[0]) * 100).toFixed(2) + "%",
        total_conversions: data[1],
        total_attempts: data[0],
      };
      break;

    case "retention":
      result = {
        retention_rate: ((data[1] / data[0]) * 100).toFixed(2) + "%",
        retained_users: data[1],
        initial_users: data[0],
      };
      break;
  }

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(
          {
            metric_type,
            period,
            results: result,
            data_points: data.length,
          },
          null,
          2
        ),
      },
    ],
  };
}

async function fileAnalyzer(args) {
  const { file_path, analysis_type } = args;

  // Simulate file analysis (in production, read and analyze actual file)
  const mockAnalysis = {
    summary: {
      file: file_path,
      word_count: 1250,
      line_count: 45,
      summary: "This document discusses implementation strategies...",
    },
    keywords: {
      file: file_path,
      top_keywords: ["implementation", "strategy", "development", "api", "integration"],
      keyword_density: { implementation: 15, strategy: 12, development: 10 },
    },
    sentiment: {
      file: file_path,
      overall_sentiment: "positive",
      score: 0.72,
      confidence: 0.85,
    },
    structure: {
      file: file_path,
      sections: ["Introduction", "Methodology", "Results", "Conclusion"],
      headings: 8,
      paragraphs: 23,
    },
  };

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(mockAnalysis[analysis_type], null, 2),
      },
    ],
  };
}

// Main server setup
const server = new Server(
  {
    name: "custom-tools-poc",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Handle tool listing
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return { tools: TOOLS };
});

// Handle tool execution
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "weather_lookup":
        return await weatherLookup(args);
      
      case "database_query":
        return await databaseQuery(args);
      
      case "calculate_metrics":
        return await calculateMetrics(args);
      
      case "file_analyzer":
        return await fileAnalyzer(args);
      
      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `Error executing tool: ${error.message}`,
        },
      ],
      isError: true,
    };
  }
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("MCP Custom Tools Server running on stdio");
}

main().catch((error) => {
  console.error("Fatal error:", error);
  process.exit(1);
});
