"""Getting a schema-shaped object out of an open-weight model. Hides which of the
three server capability levels you actually have."""

# Three modes, set in config:
#   json_schema  server-side guided decoding (vLLM, Together, Fireworks). strongest.
#   json_object  server guarantees valid JSON, not our shape. validate + re-ask.
#   prompt       schema in the prompt; extract + repair + validate. works anywhere.
#
# complete_structured(client, messages, schema, role, max_repair_attempts=2) -> schema
#   dispatch on mode -> call -> validate
#   on failure: re-ask with the pydantic error appended.
#   small models correct reliably when told WHICH FIELD is wrong,
#   much less so when told "invalid JSON"
#   exhausted -> raise StructuredOutputError(schema, raw, detail)
#
# response_format_for(schema, mode) -> provider payload, or None for prompt mode
#
# schema_instructions(schema) -> prompt text for prompt mode
#   emit field descriptions + a worked example instance.
#   small models follow examples far better than raw JSON Schema
#
# extract_json(text) -> str
#   strip ```json fences, brace-match a bare object, drop leading prose
#   ("Here is the brief:")
#
# repair_json(text) -> str
#   trailing commas, single quotes, unescaped newlines in strings, missing
#   closing braces. STRICTLY SYNTACTIC — never invent field values; a fabricated
#   Finding is worse than a failed run
