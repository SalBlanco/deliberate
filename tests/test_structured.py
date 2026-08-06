"""Structured output across the three modes. The highest-value tests here."""

# This is where open models actually break, so test the ugly inputs:
#
# extract_json:
#   - ```json fenced
#   - bare object
#   - leading prose ("Here is the brief:")
#   - <think>...</think> preceding the JSON  (Qwen3, R1 distills)
#   - two objects in one response -> take the first complete one
#
# repair_json:
#   - trailing comma
#   - single-quoted keys
#   - unescaped newline inside a string
#   - missing closing brace
#   - MUST NOT fabricate values — assert a truncated object with a missing
#     required field raises rather than filling it in
#
# complete_structured:
#   - json_schema mode passes response_format through
#   - prompt mode injects schema_instructions
#   - validation failure re-asks with the pydantic error attached
#   - repair attempts exhausted -> StructuredOutputError with raw text preserved
