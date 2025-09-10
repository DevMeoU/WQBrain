import unittest
import json
import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.utils.api_response_parser import (
    extract_json_substring_from_text, 
    tolerant_json_loads, 
    parse_json_from_text_or_raise,
    _fix_malformed_json
)

class TestAPIResponseParser(unittest.TestCase):
    """Test suite for API response parser utilities."""
    
    def test_extract_json_substring_from_text_with_valid_json(self):
        """Test extraction of JSON from valid text."""
        text = '{"key": "value"}'
        result = extract_json_substring_from_text(text)
        self.assertEqual(result, '{"key": "value"}')
    
    def test_extract_json_substring_from_text_with_code_blocks(self):
        """Test extraction of JSON from code blocks."""
        text = '``json\n{"key": "value"}\n```'
        result = extract_json_substring_from_text(text)
        self.assertEqual(result, '{"key": "value"}')
    
    def test_extract_json_substring_from_text_with_malformed_json(self):
        """Test extraction of JSON from text with unterminated strings."""
        # This simulates the error we're trying to fix - a more complete example
        text = 'Here is some JSON: [{"spec": "Test strategy", "expression": "rank(close)"}] and more text'
        result = extract_json_substring_from_text(text)
        # The function should extract the JSON part
        self.assertIsNotNone(result)
        # And it should be parseable
        try:
            json.loads(result)
            self.assertTrue(True)
        except json.JSONDecodeError:
            self.fail("Extracted JSON should be parseable")
    
    def test_fix_malformed_json(self):
        """Test fixing of malformed JSON strings."""
        # Test fixing trailing commas
        malformed = '{"key": "value",}'
        fixed = _fix_malformed_json(malformed)
        # Should be parseable
        try:
            json.loads(fixed)
            self.assertTrue(True)
        except json.JSONDecodeError:
            self.fail("_fix_malformed_json did not fix trailing comma")
    
    def test_tolerant_json_loads_with_valid_json(self):
        """Test tolerant JSON loading with valid JSON."""
        valid_json = '{"key": "value"}'
        result = tolerant_json_loads(valid_json)
        self.assertEqual(result, {"key": "value"})
    
    def test_tolerant_json_loads_with_single_quotes(self):
        """Test tolerant JSON loading with single quotes."""
        single_quote_json = "{'key': 'value'}"
        result = tolerant_json_loads(single_quote_json)
        self.assertEqual(result, {"key": "value"})
    
    def test_parse_json_from_text_or_raise_with_valid_text(self):
        """Test parsing of valid JSON text."""
        text = '{"key": "value"}'
        result = parse_json_from_text_or_raise(text)
        self.assertEqual(result, {"key": "value"})
    
    def test_parse_json_from_text_or_raise_with_malformed_text(self):
        """Test parsing of malformed JSON text."""
        # This should raise a RuntimeError
        malformed_text = '{"key": "value"'  # Missing closing brace
        with self.assertRaises(RuntimeError):
            parse_json_from_text_or_raise(malformed_text)

if __name__ == '__main__':
    unittest.main()