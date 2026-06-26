# interface/main.py — FastAPI app factory (composition root / wiring DI)
# Scaffold vacío de lógica de negocio. El governance-weaver añadirá CORS, security headers,
# middlewares y la regla anti-SQLi (vector 1) en la siguiente fase.
from fastapi import FastAPI

app = FastAPI(
    title="Reservas Sala Comunitaria",
    version="0.1.0",
    description="API de reservas — scaffold base (Arnés 020)",
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Endpoint de salud — para verificar que el entorno arranca (D3)."""
    return {"status": "ok", "version": "0.1.0"}
