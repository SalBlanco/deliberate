"""Text-based tool protocol, for open models without reliable native tool calling."""

# Used when settings.llm_native_tool_calling is false, or when a server's
# tool-call parser is misbehaving. ReAct-style: the model writes tool calls as
# tagged text, we parse them out.
#
# Wire format shown to the model (in the system prompt, with 2-3 examples —
# small models copy examples much more reliably than they follow a spec):
#
#   THOUGHT: <why this query>
#   TOOL: <tool_name>
#   ARGS: {"json": "object"}
#
#   ...we inject...
#   RESULT: <tool output>
#
#   ...until the model emits...
#   ANSWER: <final text>
#
# render_tools(tools) -> str
#   tool names, descriptions, arg schemas + worked examples for the prompt
#
# parse_turn(text) -> ToolCall | FinalAnswer | ParseError
#   tolerant: accept markdown bolding, missing colons, ARGS on the next line,
#   fenced code blocks around ARGS. models WILL deviate from the format
#
# on ParseError: re-ask once with the exact format reminder, then give up and
# treat the raw text as the final answer rather than failing the whole expert
#
# stop sequences: ["RESULT:", "\nTHOUGHT:"] so the model doesn't hallucinate
# its own tool results — the classic failure of text protocols
