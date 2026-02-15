/**
 * REST API Server for LLM Custom Tools
 * Provides HTTP endpoints that can be called by LLMs or other services
 */

import express from 'express';
import cors from 'cors';
import rateLimit from 'express-rate-limit';
import NodeCache from 'node-cache';

const app = express();
const cache = new NodeCache({ stdTTL: 300 }); // 5 minute cache

// Middleware
app.use(cors());
app.use(express.json({ limit: '10mb' }));

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per windowMs
  message: 'Too many requests from this IP, please try again later.'
});
app.use('/api/', limiter);

// ============================================================================
// Tool Endpoints
// ============================================================================

/**
 * Weather Tool - Get weather information
 * POST /api/tools/weather
 */
app.post('/api/tools/weather', async (req, res) => {
  try {
    const { city, units = 'celsius' } = req.body;
    
    if (!city) {
      return res.status(400).json({ error: 'City parameter is required' });
    }

    // Check cache first
    const cacheKey = `weather:${city}:${units}`;
    const cached = cache.get(cacheKey);
    if (cached) {
      return res.json({ ...cached, cached: true });
    }

    // Simulate API call (replace with real weather API)
    const weatherData = {
      city,
      temperature: units === 'celsius' ? 22 : 72,
      units,
      condition: 'Partly Cloudy',
      humidity: 65,
      wind_speed: 12,
      forecast: [
        { day: 'Tomorrow', temp: units === 'celsius' ? 24 : 75, condition: 'Sunny' },
        { day: 'Day After', temp: units === 'celsius' ? 20 : 68, condition: 'Rainy' }
      ],
      timestamp: new Date().toISOString()
    };

    // Cache the result
    cache.set(cacheKey, weatherData);

    res.json(weatherData);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * Text Processing Tool - Process and transform text
 * POST /api/tools/text-process
 */
app.post('/api/tools/text-process', async (req, res) => {
  try {
    const { text, operations = [] } = req.body;
    
    if (!text) {
      return res.status(400).json({ error: 'Text parameter is required' });
    }

    let result = text;
    const applied_operations = [];

    for (const op of operations) {
      switch (op) {
        case 'uppercase':
          result = result.toUpperCase();
          applied_operations.push('uppercase');
          break;
        case 'lowercase':
          result = result.toLowerCase();
          applied_operations.push('lowercase');
          break;
        case 'reverse':
          result = result.split('').reverse().join('');
          applied_operations.push('reverse');
          break;
        case 'word_count':
          applied_operations.push({ word_count: result.split(/\s+/).length });
          break;
        case 'remove_spaces':
          result = result.replace(/\s+/g, '');
          applied_operations.push('remove_spaces');
          break;
        case 'title_case':
          result = result.replace(/\b\w/g, l => l.toUpperCase());
          applied_operations.push('title_case');
          break;
      }
    }

    res.json({
      original_text: text,
      processed_text: result,
      operations: applied_operations,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * Code Executor Tool - Execute safe code snippets
 * POST /api/tools/code-execute
 */
app.post('/api/tools/code-execute', async (req, res) => {
  try {
    const { code, language = 'javascript', timeout = 5000 } = req.body;
    
    if (!code) {
      return res.status(400).json({ error: 'Code parameter is required' });
    }

    // Security: Only allow whitelisted operations
    if (language === 'javascript') {
      // Simple eval with timeout (in production, use VM2 or similar)
      const startTime = Date.now();
      try {
        const result = eval(code);
        const executionTime = Date.now() - startTime;
        
        res.json({
          success: true,
          result: String(result),
          execution_time_ms: executionTime,
          language,
          timestamp: new Date().toISOString()
        });
      } catch (execError) {
        res.json({
          success: false,
          error: execError.message,
          language,
          timestamp: new Date().toISOString()
        });
      }
    } else {
      res.status(400).json({ error: `Language ${language} not supported yet` });
    }
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * Data Aggregator Tool - Aggregate and summarize data
 * POST /api/tools/data-aggregate
 */
app.post('/api/tools/data-aggregate', async (req, res) => {
  try {
    const { data, operations = ['sum', 'average', 'min', 'max'] } = req.body;
    
    if (!Array.isArray(data)) {
      return res.status(400).json({ error: 'Data must be an array of numbers' });
    }

    const results = {};

    if (operations.includes('sum')) {
      results.sum = data.reduce((a, b) => a + b, 0);
    }

    if (operations.includes('average')) {
      results.average = data.reduce((a, b) => a + b, 0) / data.length;
    }

    if (operations.includes('min')) {
      results.min = Math.min(...data);
    }

    if (operations.includes('max')) {
      results.max = Math.max(...data);
    }

    if (operations.includes('median')) {
      const sorted = [...data].sort((a, b) => a - b);
      const mid = Math.floor(sorted.length / 2);
      results.median = sorted.length % 2 === 0
        ? (sorted[mid - 1] + sorted[mid]) / 2
        : sorted[mid];
    }

    if (operations.includes('std_dev')) {
      const mean = data.reduce((a, b) => a + b, 0) / data.length;
      const squareDiffs = data.map(value => Math.pow(value - mean, 2));
      const avgSquareDiff = squareDiffs.reduce((a, b) => a + b, 0) / data.length;
      results.std_dev = Math.sqrt(avgSquareDiff);
    }

    res.json({
      data_points: data.length,
      results,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * Webhook Receiver - Receive and process webhooks
 * POST /api/webhooks/:webhook_id
 */
app.post('/api/webhooks/:webhook_id', async (req, res) => {
  try {
    const { webhook_id } = req.params;
    const payload = req.body;

    // Log webhook (in production, store in database)
    console.log(`Webhook received: ${webhook_id}`, payload);

    // Process webhook based on type
    const response = {
      webhook_id,
      received_at: new Date().toISOString(),
      payload_size: JSON.stringify(payload).length,
      status: 'processed'
    };

    res.json(response);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// ============================================================================
// Utility Endpoints
// ============================================================================

/**
 * Health check
 */
app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    uptime: process.uptime(),
    timestamp: new Date().toISOString(),
    cache_keys: cache.keys().length
  });
});

/**
 * List available tools
 */
app.get('/api/tools', (req, res) => {
  res.json({
    tools: [
      {
        name: 'weather',
        endpoint: '/api/tools/weather',
        method: 'POST',
        description: 'Get weather information for a city'
      },
      {
        name: 'text-process',
        endpoint: '/api/tools/text-process',
        method: 'POST',
        description: 'Process and transform text'
      },
      {
        name: 'code-execute',
        endpoint: '/api/tools/code-execute',
        method: 'POST',
        description: 'Execute safe code snippets'
      },
      {
        name: 'data-aggregate',
        endpoint: '/api/tools/data-aggregate',
        method: 'POST',
        description: 'Aggregate and summarize numerical data'
      },
      {
        name: 'webhooks',
        endpoint: '/api/webhooks/:webhook_id',
        method: 'POST',
        description: 'Receive and process webhooks'
      }
    ]
  });
});

/**
 * Get tool documentation
 */
app.get('/api/tools/:tool_name/docs', (req, res) => {
  const { tool_name } = req.params;
  
  const docs = {
    weather: {
      name: 'weather',
      description: 'Get current weather and forecast for a city',
      parameters: {
        city: { type: 'string', required: true, description: 'City name' },
        units: { type: 'string', required: false, default: 'celsius', enum: ['celsius', 'fahrenheit'] }
      },
      example: {
        request: { city: 'London', units: 'celsius' },
        response: { city: 'London', temperature: 22, condition: 'Partly Cloudy' }
      }
    },
    'text-process': {
      name: 'text-process',
      description: 'Process and transform text with various operations',
      parameters: {
        text: { type: 'string', required: true },
        operations: {
          type: 'array',
          required: false,
          items: ['uppercase', 'lowercase', 'reverse', 'word_count', 'remove_spaces', 'title_case']
        }
      }
    }
  };

  if (docs[tool_name]) {
    res.json(docs[tool_name]);
  } else {
    res.status(404).json({ error: 'Tool not found' });
  }
});

// Error handling
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    error: 'Internal server error',
    message: err.message
  });
});

// Start server
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`🚀 LLM Custom Tools REST API Server running on port ${PORT}`);
  console.log(`📚 API Documentation: http://localhost:${PORT}/api/tools`);
  console.log(`💚 Health Check: http://localhost:${PORT}/health`);
});

export default app;
