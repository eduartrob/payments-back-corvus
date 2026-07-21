from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

from src.config.database import crear_tablas, SessionLocal
from src.models.pago import Suscripcion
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

def verificar_vencimientos_auto():
    """Corre automáticamente cada 24 horas."""
    db = SessionLocal()
    try:
        subs = db.query(Suscripcion).filter(
            Suscripcion.estado == "activa",
            Suscripcion.fecha_fin < datetime.now()
        ).all()
        for sub in subs:
            sub.estado = "vencida"
        db.commit()
        print(f"✅ Vencimientos verificados: {len(subs)} suscripciones desactivadas")
    finally:
        db.close()

@app.on_event("startup")
def startup():
    crear_tablas()

    # Tarea automática cada 24 horas
    scheduler = BackgroundScheduler()
    scheduler.add_job(verificar_vencimientos_auto, "interval", hours=24)
    scheduler.start()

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