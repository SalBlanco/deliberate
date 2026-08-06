"""FastAPI application factory."""

# create_app() -> FastAPI
#   CORS: wide open in dev, the front-end is a separate origin
#   include routes
#   startup:  datasources.registry.health_check() -> log what's unconfigured
#             ping LLM_BASE_URL /v1/models -> fail fast and loudly if the model
#             server isn't up. this is the #1 thing that breaks a demo
#   shutdown: close httpx clients
#
# app = create_app()   # uvicorn cityhall.api.app:app
