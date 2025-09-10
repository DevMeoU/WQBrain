import json
import logging
import re
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

def extract_json_substring_from_text(text: str) -> Optional[str]:
    """
    Try to extract a JSON substring from arbitrary text.
    Handles fenced codeblocks like ```json ... ``` or ``` ... ```
    Falls back to finding first '{' and matching '}' pair.
    Enhanced to handle malformed JSON with unterminated strings.
    """
    if not text:
        return None
    s = text.strip()

    # Remove leading/trailing BOMs/spaces
    # 1) fenced block ```json ... ```
    m = re.search(r'```(?:json)?\s*(.*?)\s*```', s, flags=re.DOTALL | re.IGNORECASE)
    if m:
        candidate = m.group(1).strip()
        # sometimes fence contains a leading "json\n"
        if candidate.lower().startswith("json\n"):
            candidate = candidate.split("\n", 1)[1]
        # Fix common JSON issues in the candidate
        candidate = _fix_malformed_json(candidate)
        return candidate

    # 2) Look for a JSON array at the beginning of the text
    # This handles cases where the LLM returns the JSON array directly
    if s.startswith("[") or s.startswith("{"):
        # Try to extract balanced braces/brackets
        start = 0
        depth = 0
        in_str = False
        esc = False
        opening = None
        for i in range(start, len(s)):
            ch = s[i]
            if ch == '"' and not esc:
                in_str = not in_str
            if not in_str:
                if opening is None and ch in "{[":
                    opening = ch
                    depth = 1
                elif ch in "{[":
                    depth += 1
                elif ch in "}]":
                    depth -= 1
                    if depth == 0:
                        # return substring from start..i inclusive
                        candidate = s[start:i+1]
                        # Fix common JSON issues in the candidate
                        candidate = _fix_malformed_json(candidate)
                        return candidate
            if ch == "\\" and not esc:
                esc = True
            else:
                esc = False

    # 3) Find first '{' or '[' and try to extract balanced JSON
    idx1 = s.find("{")
    idx2 = s.find("[")
    if idx1 == -1 and idx2 == -1:
        return None
    if idx1 == -1:
        start = idx2
        opening_char = "["
    elif idx2 == -1:
        start = idx1
        opening_char = "{"
    else:
        start = min(idx1, idx2)
        opening_char = "[" if start == idx2 else "{"

    # Walk forward and try to find a balanced JSON object/array
    depth = 1 if opening_char == "{" else 1
    in_str = False
    esc = False
    # Set the correct closing character
    closing_char = "}" if opening_char == "{" else "]"
    
    for i in range(start + 1, len(s)):
        ch = s[i]
        if ch == '"' and not esc:
            in_str = not in_str
        if not in_str:
            if ch == opening_char:
                depth += 1
            elif ch == closing_char:
                depth -= 1
                if depth == 0:
                    # return substring from start..i inclusive
                    candidate = s[start:i+1]
                    # Fix common JSON issues in the candidate
                    candidate = _fix_malformed_json(candidate)
                    return candidate
        if ch == "\\" and not esc:
            esc = True
        else:
            esc = False
    
    # If we didn't find a balanced structure, try to extract what we can
    # This handles cases with unterminated strings or other JSON issues
    if start >= 0:
        # Extract from the start position to the end of the string
        candidate = s[start:]
        # Try to fix common JSON issues
        candidate = _fix_malformed_json(candidate)
        return candidate
        
    return None


def _fix_malformed_json(json_str: str) -> str:
    """
    Attempt to fix common JSON formatting issues, particularly unterminated strings.
    """
    if not json_str:
        return json_str
        
    # Fix common escape sequence issues
    # Replace unescaped quotes inside strings with escaped quotes
    # This is a simplified approach - in a real-world scenario, we'd need a more sophisticated parser
    fixed = json_str
    
    # Fix trailing commas before closing braces/brackets
    fixed = re.sub(r',(\s*[}\]])', r'\1', fixed)
    
    # Try to fix unterminated strings by ensuring all quotes are properly closed
    # Count quotes outside of escape sequences
    quote_count = 0
    in_escape = False
    for i, ch in enumerate(fixed):
        if ch == '\\' and not in_escape:
            in_escape = True
        elif ch == '"' and not in_escape:
            quote_count += 1
        else:
            in_escape = False
    
    # If we have an odd number of quotes, try to fix by adding a closing quote at the end
    # This is a heuristic and may not work in all cases
    if quote_count % 2 == 1:
        # Try to find the last unclosed string and close it
        # This is a simplified approach
        fixed = fixed.rstrip() + '"'
    
    return fixed


def tolerant_json_loads(candidate: str):
    """
    Try json.loads with a few tolerant fallbacks:
      - direct json.loads
      - replace single quotes with double quotes if safe (no double quotes present)
      - try decode unicode_escape then loads
      - attempt to fix common JSON issues
    """
    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        # Log the specific error for debugging
        logger.debug(f"JSON decode error: {e}")
        logger.debug(f"Problematic JSON (first 1000 chars): {candidate[:1000]}")
        
        # If there are single quotes and no double quotes, try naive replace (best-effort)
        if '"' not in candidate and "'" in candidate:
            try:
                return json.loads(candidate.replace("'", '"'))
            except Exception:
                pass
        # Try unescape common escapes then load
        try:
            unescaped = bytes(candidate, "utf-8").decode("unicode_escape")
            return json.loads(unescaped)
        except Exception:
            pass
            
        # Try to fix common JSON issues and retry
        try:
            fixed_candidate = _fix_malformed_json(candidate)
            if fixed_candidate != candidate:
                logger.debug("Attempting to parse fixed JSON")
                return json.loads(fixed_candidate)
        except Exception:
            pass
            
        # If all fallbacks fail, raise the original exception
        raise e


def parse_json_from_text_or_raise(text: str):
    """
    Extract and parse JSON from arbitrary response text.
    Raises RuntimeError with helpful log if none found or parse fails.
    Enhanced with better error handling and logging.
    """
    if not text:
        raise RuntimeError("Empty response body")

    # Quick try direct parse
    try:
        return json.loads(text)
    except Exception as direct_error:
        # Store the direct parsing error for debugging
        direct_error_msg = str(direct_error)
        logger.debug(f"Direct JSON parse failed: {direct_error_msg}")
        pass

    # try to extract substring that looks like JSON
    candidate = extract_json_substring_from_text(text)
    if candidate:
        try:
            return tolerant_json_loads(candidate)
        except Exception as e:
            # Log candidate for debugging
            logger.debug("JSON candidate extraction failed. Candidate (first 1000 chars): %s", candidate[:1000].replace("\n","\\n"))
            raise RuntimeError(f"JSON parse failed on extracted candidate: {e}") from e

    # nothing worked -> write raw body to debug file and raise
    try:
        with open("bad_responses.log", "a", encoding="utf-8") as f:
            f.write("---- RAW RESPONSE ----\n")
            f.write(text + "\n\n")
    except Exception:
        logger.exception("Failed to write bad_responses.log")

    # Provide more detailed error information
    error_details = f"Failed to extract JSON from response. "
    if 'direct_error_msg' in locals():
        error_details += f"Direct parse error: {direct_error_msg}. "
    error_details += "See bad_responses.log for raw content."
    raise RuntimeError(error_details)


def extract_affordable_tokens_from_error(text: str) -> Optional[int]:
    """
    From OpenRouter 402 error messages extract the 'can only afford N' token number.
    Returns int or None.
    """
    if not text:
        return None
    m = re.search(r'can only afford\s*([0-9,]+)', text, flags=re.IGNORECASE)
    if m:
        return int(m.group(1).replace(",", ""))
    return None