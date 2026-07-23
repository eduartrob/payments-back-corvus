from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CrearPagoRequest(BaseModel):
    alumno_email: str
    user_id:      Optional[str] = None   # UUID del usuario para notificaciones
    concepto:     str
    monto:        float
    metodo:       str

class PagoResponse(BaseModel):
    id:              int
    alumno_email:    str
    concepto:        str
    monto:           float
    metodo:          str
    estado:          str
    url_pago:        Optional[str] = None
    codigo_efectivo: Optional[str] = None
    created_at:      datetime

    class Config:
        from_attributes = True

class SuscripcionResponse(BaseModel):
    id:           int
    alumno_email: str
    plan:         str
    estado:       str
    fecha_inicio: datetime
    fecha_fin:    Optional[datetime] = None

    class Config:
        from_attributes = True

class BatchVerificarRequest(BaseModel):
    emails: list[str]