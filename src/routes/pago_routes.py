from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import datetime

from src.config.database import get_db
from src.schemas.pago_schema import CrearPagoRequest, PagoResponse, SuscripcionResponse
from src.services.pago_service import PagoService, PLANES_PRECIOS
from src.models.pago import Suscripcion

router = APIRouter(prefix="/pagos", tags=["Pagos"])

@router.get("/planes")
def obtener_planes():
    """Devuelve el catálogo oficial de planes y precios (fuente de verdad del servidor)."""
    return {
        "planes": [
            {"concepto": concepto, "monto": monto, "moneda": "MXN"}
            for concepto, monto in PLANES_PRECIOS.items()
        ]
    }

@router.post("/crear", response_model=PagoResponse)
def crear_pago(req: CrearPagoRequest, db: Session = Depends(get_db)):
    return PagoService(db).crear_pago(
        req.alumno_email, req.concepto, req.monto, req.metodo,
        user_id=req.user_id
    )

@router.get("/alumno/{email}")
def pagos_alumno(email: str, db: Session = Depends(get_db)):
    pagos = PagoService(db).pagos_por_email(email)
    return {"email": email, "total": len(pagos), "pagos": pagos}

@router.get("/suscripcion/{email}")
def verificar_suscripcion(email: str, db: Session = Depends(get_db)):
    return PagoService(db).verificar_suscripcion(email)

@router.post("/suscripcion/cancelar/{email}")
def cancelar_suscripcion(email: str, db: Session = Depends(get_db)):
    return PagoService(db).cancelar_suscripcion(email)

from src.schemas.pago_schema import BatchVerificarRequest
@router.post("/suscripciones/batch-verificar")
def verificar_suscripciones_batch(req: BatchVerificarRequest, db: Session = Depends(get_db)):
    return PagoService(db).verificar_suscripciones_batch(req.emails)

@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    print(f"📩 Webhook: {data}")
    if data.get("type") == "payment":
        payment_id = data.get("data", {}).get("id")
        if payment_id:
            PagoService(db).procesar_webhook(str(payment_id))
    return {"status": "ok"}

@router.get("/resultado")
def resultado(estado: str, id: int, db: Session = Depends(get_db)):
    pago = PagoService(db).obtener_pago(id)
    return {
        "mensaje":  f"Pago {estado}",
        "pago_id":  pago.id,
        "concepto": pago.concepto,
        "monto":    pago.monto,
        "estado":   pago.estado,
        "url_pago": pago.url_pago,
    }

@router.post("/suscripciones/verificar-vencimientos")
def verificar_vencimientos(db: Session = Depends(get_db)):
    """Desactiva suscripciones vencidas."""
    subs_vencidas = db.query(Suscripcion).filter(
        Suscripcion.estado == "activa",
        Suscripcion.fecha_fin < datetime.now()
    ).all()

    for sub in subs_vencidas:
        sub.estado = "vencida"

    db.commit()
    return {
        "vencidas": len(subs_vencidas),
        "mensaje": f"{len(subs_vencidas)} suscripciones desactivadas"
    }

@router.get("/{pago_id}", response_model=PagoResponse)
def obtener_pago(pago_id: int, db: Session = Depends(get_db)):
    return PagoService(db).obtener_pago(pago_id)