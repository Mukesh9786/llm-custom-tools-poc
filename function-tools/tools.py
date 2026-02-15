"""
Function Calling Tools for LLMs
This module demonstrates direct function calling integration with Claude API
"""

from anthropic import Anthropic
from typing import Dict, List, Any, Optional
import json
import os
from datetime import datetime

class FunctionToolsManager:
    """Manager for function-based tools that can be called by LLMs"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.tools = self._define_tools()
    
    def _define_tools(self) -> List[Dict[str, Any]]:
        """Define all available tools"""
        return [
            {
                "name": "advanced_calculator",
                "description": "Perform advanced mathematical calculations including statistical operations",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "operation": {
                            "type": "string",
                            "enum": ["add", "subtract", "multiply", "divide", "power", "sqrt", "mean", "median", "std_dev"],
                            "description": "Mathematical operation to perform"
                        },
                        "numbers": {
                            "type": "array",
                            "items": {"type": "number"},
                            "description": "List of numbers for the operation"
                        }
                    },
                    "required": ["operation", "numbers"]
                }
            },
            {
                "name": "text_analyzer",
                "description": "Analyze text and extract various metrics and insights",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "text": {
                            "type": "string",
                            "description": "Text to analyze"
                        },
                        "analysis_types": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": ["word_count", "char_count", "sentence_count", "readability", "keywords"]
                            },
                            "description": "Types of analysis to perform"
                        }
                    },
                    "required": ["text", "analysis_types"]
                }
            },
            {
                "name": "data_transformer",
                "description": "Transform data between different formats (JSON, CSV, XML)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "data": {
                            "type": "string",
                            "description": "Input data to transform"
                        },
                        "input_format": {
                            "type": "string",
                            "enum": ["json", "csv", "xml"],
                            "description": "Format of input data"
                        },
                        "output_format": {
                            "type": "string",
                            "enum": ["json", "csv", "xml"],
                            "description": "Desired output format"
                        }
                    },
                    "required": ["data", "input_format", "output_format"]
                }
            },
            {
                "name": "time_utilities",
                "description": "Perform time-related calculations and conversions",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "operation": {
                            "type": "string",
                            "enum": ["timezone_convert", "date_diff", "add_duration", "format_date"],
                            "description": "Time operation to perform"
                        },
                        "params": {
                            "type": "object",
                            "description": "Parameters specific to the operation"
                        }
                    },
                    "required": ["operation", "params"]
                }
            }
        ]
    
    def advanced_calculator(self, operation: str, numbers: List[float]) -> Dict[str, Any]:
        """Execute calculator operations"""
        import math
        import statistics
        
        try:
            if operation == "add":
                result = sum(numbers)
            elif operation == "subtract":
                result = numbers[0] - sum(numbers[1:])
            elif operation == "multiply":
                result = 1
                for num in numbers:
                    result *= num
            elif operation == "divide":
                result = numbers[0]
                for num in numbers[1:]:
                    result /= num
            elif operation == "power":
                result = numbers[0] ** numbers[1]
            elif operation == "sqrt":
                result = math.sqrt(numbers[0])
            elif operation == "mean":
                result = statistics.mean(numbers)
            elif operation == "median":
                result = statistics.median(numbers)
            elif operation == "std_dev":
                result = statistics.stdev(numbers) if len(numbers) > 1 else 0
            else:
                return {"error": f"Unknown operation: {operation}"}
            
            return {
                "operation": operation,
                "input": numbers,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": str(e)}
    
    def text_analyzer(self, text: str, analysis_types: List[str]) -> Dict[str, Any]:
        """Analyze text and return metrics"""
        results = {}
        
        if "word_count" in analysis_types:
            results["word_count"] = len(text.split())
        
        if "char_count" in analysis_types:
            results["char_count"] = len(text)
            results["char_count_no_spaces"] = len(text.replace(" ", ""))
        
        if "sentence_count" in analysis_types:
            results["sentence_count"] = text.count('.') + text.count('!') + text.count('?')
        
        if "readability" in analysis_types:
            words = len(text.split())
            sentences = max(1, text.count('.') + text.count('!') + text.count('?'))
            avg_words_per_sentence = words / sentences
            results["readability"] = {
                "avg_words_per_sentence": round(avg_words_per_sentence, 2),
                "complexity": "simple" if avg_words_per_sentence < 15 else "moderate" if avg_words_per_sentence < 25 else "complex"
            }
        
        if "keywords" in analysis_types:
            words = text.lower().split()
            word_freq = {}
            for word in words:
                if len(word) > 3:  # Only count words longer than 3 characters
                    word_freq[word] = word_freq.get(word, 0) + 1
            top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            results["keywords"] = [{"word": word, "frequency": freq} for word, freq in top_keywords]
        
        return {
            "analysis_results": results,
            "text_length": len(text),
            "timestamp": datetime.now().isoformat()
        }
    
    def data_transformer(self, data: str, input_format: str, output_format: str) -> Dict[str, Any]:
        """Transform data between formats"""
        try:
            # Simplified transformation (in production, use proper libraries)
            if input_format == "json" and output_format == "csv":
                data_obj = json.loads(data)
                if isinstance(data_obj, list):
                    keys = data_obj[0].keys()
                    csv_output = ",".join(keys) + "\n"
                    for item in data_obj:
                        csv_output += ",".join(str(item[k]) for k in keys) + "\n"
                    return {"transformed_data": csv_output, "format": "csv"}
            
            elif input_format == "csv" and output_format == "json":
                lines = data.strip().split("\n")
                headers = lines[0].split(",")
                result = []
                for line in lines[1:]:
                    values = line.split(",")
                    result.append(dict(zip(headers, values)))
                return {"transformed_data": json.dumps(result, indent=2), "format": "json"}
            
            else:
                return {"message": f"Transformation from {input_format} to {output_format} not yet implemented"}
        
        except Exception as e:
            return {"error": str(e)}
    
    def time_utilities(self, operation: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Perform time-related operations"""
        from datetime import datetime, timedelta
        
        try:
            if operation == "date_diff":
                date1 = datetime.fromisoformat(params["date1"])
                date2 = datetime.fromisoformat(params["date2"])
                diff = abs((date2 - date1).days)
                return {"difference_days": diff, "dates": [params["date1"], params["date2"]]}
            
            elif operation == "add_duration":
                base_date = datetime.fromisoformat(params["date"])
                days = params.get("days", 0)
                hours = params.get("hours", 0)
                new_date = base_date + timedelta(days=days, hours=hours)
                return {"original": params["date"], "new_date": new_date.isoformat()}
            
            elif operation == "format_date":
                date = datetime.fromisoformat(params["date"])
                format_type = params.get("format", "%Y-%m-%d %H:%M:%S")
                return {"formatted": date.strftime(format_type)}
            
            else:
                return {"error": f"Unknown operation: {operation}"}
        
        except Exception as e:
            return {"error": str(e)}
    
    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name"""
        if tool_name == "advanced_calculator":
            return self.advanced_calculator(**tool_input)
        elif tool_name == "text_analyzer":
            return self.text_analyzer(**tool_input)
        elif tool_name == "data_transformer":
            return self.data_transformer(**tool_input)
        elif tool_name == "time_utilities":
            return self.time_utilities(**tool_input)
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    
    def chat_with_tools(self, user_message: str, max_iterations: int = 5) -> str:
        """
        Chat with Claude using tools
        Handles tool calling loop automatically
        """
        messages = [{"role": "user", "content": user_message}]
        
        for _ in range(max_iterations):
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                tools=self.tools,
                messages=messages
            )
            
            # Check if we're done
            if response.stop_reason == "end_turn":
                # Extract final text response
                for block in response.content:
                    if hasattr(block, "text"):
                        return block.text
                return "No response generated"
            
            # Process tool uses
            if response.stop_reason == "tool_use":
                # Add assistant's response to messages
                messages.append({"role": "assistant", "content": response.content})
                
                # Execute all tool calls
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        tool_result = self.execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(tool_result)
                        })
                
                # Add tool results to messages
                messages.append({"role": "user", "content": tool_results})
            else:
                break
        
        return "Max iterations reached without completion"


# Example usage
if __name__ == "__main__":
    print("Function Tools POC - Example Usage")
    print("=" * 50)
    
    # Initialize manager
    manager = FunctionToolsManager()
    
    # Example 1: Calculator
    print("\n1. Calculator Example:")
    result = manager.advanced_calculator("mean", [10, 20, 30, 40, 50])
    print(json.dumps(result, indent=2))
    
    # Example 2: Text Analysis
    print("\n2. Text Analysis Example:")
    text = "This is a sample text for analysis. It contains multiple sentences. We can extract various metrics from it."
    result = manager.text_analyzer(text, ["word_count", "sentence_count", "readability"])
    print(json.dumps(result, indent=2))
    
    # Example 3: Time Utilities
    print("\n3. Time Utilities Example:")
    result = manager.time_utilities("date_diff", {
        "date1": "2024-01-01T00:00:00",
        "date2": "2024-12-31T00:00:00"
    })
    print(json.dumps(result, indent=2))
    
    print("\n" + "=" * 50)
    print("To use with Claude API, set ANTHROPIC_API_KEY environment variable")
    print("Then call: manager.chat_with_tools('Calculate the mean of 1, 2, 3, 4, 5')")
