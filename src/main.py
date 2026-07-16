from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config.database import crear_tablas
from src.routes.pago_routes import router

app = FastAPI(
    title       = "Microservicio de Pagos",
    description = "Gestión de pagos con MercadoPago — Checkout Pro",
    version     = "1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)

@app.on_event("startup")
def startup():
    crear_tablas()
    print("🚀 Microservicio de pagos corriendo en puerto 8001")

@app.get("/")
def root():
    return {
        "servicio": "Microservicio de Pagos",
        "version":  "1.0.0",
        "status":   "✅ Activo",
        "docs":     "http://localhost:8001/docs",
    }

app.include_router(router)