"""Runtime configuration: where inference happens, which model plays each role,
which city we answer for."""

# Settings (loaded from .env)
#   - llm_base_url / llm_api_key / llm_model      -> OpenAI-compatible endpoint
#   - per-role model overrides: mayor, expert, debate, utility
#   - temperature, max_tokens, timeout, retries, concurrency
#   - llm_structured_mode: json_schema | json_object | prompt
#   - llm_native_tool_calling: bool
#   - jurisdiction: city, state, county  (default: Hialeah, FL / Miami-Dade)
#   - debate_rounds, max_experts
#   - data source creds: arcgis, socrata, census, search
#   - corpus_dir for local PDFs
#
# enum Role = mayor | expert | debate | utility
# enum StructuredMode = json_schema | json_object | prompt
#
# model_for(role) -> role override, else global default
# get_settings() -> cached singleton
