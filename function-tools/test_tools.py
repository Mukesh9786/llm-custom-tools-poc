"""
Test suite for LLM custom tools
Run with: pytest test_tools.py
"""

import pytest
import json
from tools import FunctionToolsManager

@pytest.fixture
def manager():
    """Create a manager instance for testing"""
    return FunctionToolsManager()

class TestCalculatorTool:
    """Test the calculator tool"""
    
    def test_addition(self, manager):
        result = manager.advanced_calculator("add", [1, 2, 3, 4])
        assert result["result"] == 10
        assert result["operation"] == "add"
    
    def test_subtraction(self, manager):
        result = manager.advanced_calculator("subtract", [10, 3, 2])
        assert result["result"] == 5
    
    def test_multiplication(self, manager):
        result = manager.advanced_calculator("multiply", [2, 3, 4])
        assert result["result"] == 24
    
    def test_division(self, manager):
        result = manager.advanced_calculator("divide", [100, 2, 5])
        assert result["result"] == 10
    
    def test_mean(self, manager):
        result = manager.advanced_calculator("mean", [10, 20, 30, 40, 50])
        assert result["result"] == 30
    
    def test_median(self, manager):
        result = manager.advanced_calculator("median", [1, 2, 3, 4, 5])
        assert result["result"] == 3
    
    def test_std_dev(self, manager):
        result = manager.advanced_calculator("std_dev", [2, 4, 4, 4, 5, 5, 7, 9])
        assert abs(result["result"] - 2.138) < 0.01
    
    def test_power(self, manager):
        result = manager.advanced_calculator("power", [2, 3])
        assert result["result"] == 8
    
    def test_sqrt(self, manager):
        result = manager.advanced_calculator("sqrt", [16])
        assert result["result"] == 4
    
    def test_division_by_zero(self, manager):
        result = manager.advanced_calculator("divide", [10, 0])
        assert "error" in result

class TestTextAnalyzer:
    """Test the text analyzer tool"""
    
    def test_word_count(self, manager):
        text = "Hello world this is a test"
        result = manager.text_analyzer(text, ["word_count"])
        assert result["analysis_results"]["word_count"] == 6
    
    def test_char_count(self, manager):
        text = "Hello"
        result = manager.text_analyzer(text, ["char_count"])
        assert result["analysis_results"]["char_count"] == 5
        assert result["analysis_results"]["char_count_no_spaces"] == 5
    
    def test_sentence_count(self, manager):
        text = "First sentence. Second sentence! Third sentence?"
        result = manager.text_analyzer(text, ["sentence_count"])
        assert result["analysis_results"]["sentence_count"] == 3
    
    def test_readability_simple(self, manager):
        text = "This is simple. Very short. Easy to read."
        result = manager.text_analyzer(text, ["readability"])
        assert result["analysis_results"]["readability"]["complexity"] == "simple"
    
    def test_keywords(self, manager):
        text = "machine learning and artificial intelligence enable machine learning applications"
        result = manager.text_analyzer(text, ["keywords"])
        keywords = result["analysis_results"]["keywords"]
        assert len(keywords) > 0
        assert any(k["word"] == "machine" for k in keywords)
    
    def test_multiple_analyses(self, manager):
        text = "Test text for analysis."
        result = manager.text_analyzer(text, ["word_count", "char_count", "sentence_count"])
        assert "word_count" in result["analysis_results"]
        assert "char_count" in result["analysis_results"]
        assert "sentence_count" in result["analysis_results"]

class TestDataTransformer:
    """Test the data transformer tool"""
    
    def test_json_to_csv(self, manager):
        json_data = '[{"name":"Alice","age":30},{"name":"Bob","age":25}]'
        result = manager.data_transformer(json_data, "json", "csv")
        assert result["format"] == "csv"
        assert "name,age" in result["transformed_data"]
        assert "Alice,30" in result["transformed_data"]
    
    def test_csv_to_json(self, manager):
        csv_data = "name,age\nAlice,30\nBob,25"
        result = manager.data_transformer(csv_data, "csv", "json")
        assert result["format"] == "json"
        data = json.loads(result["transformed_data"])
        assert len(data) == 2
        assert data[0]["name"] == "Alice"
    
    def test_invalid_format(self, manager):
        result = manager.data_transformer("data", "xml", "yaml")
        assert "message" in result or "error" in result

class TestTimeUtilities:
    """Test time-related utilities"""
    
    def test_date_diff(self, manager):
        result = manager.time_utilities("date_diff", {
            "date1": "2024-01-01T00:00:00",
            "date2": "2024-01-11T00:00:00"
        })
        assert result["difference_days"] == 10
    
    def test_add_duration_days(self, manager):
        result = manager.time_utilities("add_duration", {
            "date": "2024-01-01T00:00:00",
            "days": 5
        })
        assert "2024-01-06" in result["new_date"]
    
    def test_add_duration_hours(self, manager):
        result = manager.time_utilities("add_duration", {
            "date": "2024-01-01T00:00:00",
            "hours": 24
        })
        assert "2024-01-02" in result["new_date"]
    
    def test_format_date(self, manager):
        result = manager.time_utilities("format_date", {
            "date": "2024-01-15T14:30:00",
            "format": "%Y-%m-%d"
        })
        assert result["formatted"] == "2024-01-15"

class TestToolExecution:
    """Test the tool execution manager"""
    
    def test_execute_calculator(self, manager):
        result = manager.execute_tool("advanced_calculator", {
            "operation": "add",
            "numbers": [1, 2, 3]
        })
        assert result["result"] == 6
    
    def test_execute_text_analyzer(self, manager):
        result = manager.execute_tool("text_analyzer", {
            "text": "Hello world",
            "analysis_types": ["word_count"]
        })
        assert result["analysis_results"]["word_count"] == 2
    
    def test_unknown_tool(self, manager):
        result = manager.execute_tool("nonexistent_tool", {})
        assert "error" in result
        assert "not found" in result["error"].lower()

class TestErrorHandling:
    """Test error handling across tools"""
    
    def test_calculator_invalid_operation(self, manager):
        result = manager.advanced_calculator("invalid_op", [1, 2])
        assert "error" in result
    
    def test_text_analyzer_empty_text(self, manager):
        result = manager.text_analyzer("", ["word_count"])
        assert result["analysis_results"]["word_count"] == 0
    
    def test_time_utilities_invalid_date(self, manager):
        result = manager.time_utilities("date_diff", {
            "date1": "invalid",
            "date2": "2024-01-01T00:00:00"
        })
        assert "error" in result

class TestInputValidation:
    """Test input validation"""
    
    def test_calculator_empty_numbers(self, manager):
        result = manager.advanced_calculator("add", [])
        assert "error" in result or result["result"] == 0
    
    def test_text_analyzer_none_text(self, manager):
        with pytest.raises(TypeError):
            manager.text_analyzer(None, ["word_count"])

# Integration tests (require API key)
class TestIntegration:
    """Integration tests with Claude API"""
    
    @pytest.mark.skipif(
        not hasattr(FunctionToolsManager, 'chat_with_tools'),
        reason="API key not configured"
    )
    def test_calculator_integration(self):
        # This would test actual API integration
        # Only runs if API key is available
        pass

if __name__ == "__main__":
    print("Running LLM Custom Tools Test Suite")
    print("=" * 60)
    pytest.main([__file__, "-v", "--tb=short"])
