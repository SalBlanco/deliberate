"""OpenAI-compatible async client. Targets any open-source serving stack:
vLLM, Ollama, llama.cpp, TGI, Together, Groq, Fireworks, OpenRouter."""

# LLMClient(settings)
#   holds AsyncOpenAI(base_url, api_key) + a semaphore capping concurrency
#   (8 experts fan out at once; one local GPU wants this low)
#
#   complete(messages, role, tools?, response_format?, temperature?, max_tokens?)
#       -> Completion{text, tool_calls[], finish_reason, usage, reasoning?}
#       resolve model from role; acquire semaphore; call; strip_reasoning; normalize
#
#   stream(messages, role) -> yields text deltas
#       for the SSE transcript. no tool support here — partial tool-arg
#       accumulation differs per provider and isn't worth the coupling
#
#   _with_retries: backoff on timeout / 429 / 5xx
#       do NOT retry 400 — a bad guided-decoding schema fails identically
#       every time and retrying just hides the bug
#
# strip_reasoning(text) -> (answer, reasoning?)
#   reasoning-tuned open models (Qwen3, R1 distills) inline <think>...</think>.
#   left in place it corrupts JSON parsing, so every completion passes through here
#
# get_client() -> cached singleton (shared semaphore + connection pool)
