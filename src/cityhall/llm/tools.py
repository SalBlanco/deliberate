"""The tool-calling loop. An expert researching its domain is: call a source, read
the result, decide if that's enough, call again."""

# Two paths, chosen by settings.llm_native_tool_calling:
#   native  OpenAI-style tools/tool_calls. works on Qwen 2.5/3, Mistral, Llama 3.1+,
#           Hermes — IF the server was started with a matching tool-call parser.
#           quality varies by model much more than the uniform API suggests.
#   text    delegate to council/protocol.py. slower, but the only option for models
#           with no tool training, and the honest fallback when a parser misbehaves.
#
# ToolFn = async (args: dict) -> str
# ToolCallRecord: name, arguments, result, error?, duration_ms
# ToolLoopResult: messages[], calls[], final_text, hit_iteration_cap
#
# run_tool_loop(client, messages, tools, implementations, role, max_iterations=6)
#   loop:
#     complete(messages, tools=tools)
#     no tool_calls -> done, return final text
#     else: run each call, append tool results to messages, continue
#   cap is a REAL ceiling, not a suggestion — a small model that has decided a
#   query is failing will retry it forever. on cap: set hit_iteration_cap and let
#   the caller decide (expert should file a brief noting the gap, not silently
#   report partial research as complete)
#
#   tool errors are returned TO THE MODEL as tool results, never raised.
#   "this dataset is unavailable" is something the expert should reason about
#   and disclose in its unknowns[]
#
# normalize_tool_calls(raw) -> [(name, args)]
#   providers disagree on wrapper shape; open models often emit `arguments` as a
#   JSON *string* needing the same repair as extract_json — reuse it
