from sqlalchemy import Column, String, Float, DateTime, Integer, JSON
from sqlalchemy.sql import func
from src.config.database import Base

class Pago(Base):
    __tablename__ = "pagos"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    alumno_email     = Column(String, nullable=False)
    user_id          = Column(String, nullable=True)   # UUID del usuario (para RabbitMQ)
    concepto         = Column(String, nullable=False)
    monto            = Column(Float,  nullable=False)
    moneda           = Column(String, default="MXN")
    metodo           = Column(String, nullable=False)
    estado           = Column(String, default="pendiente")
    mp_preference_id = Column(String, nullable=True)
    mp_payment_id    = Column(String, nullable=True)
    ticket_data      = Column(JSON, nullable=True)
    created_at       = Column(DateTime, server_default=func.now())
    updated_at       = Column(DateTime, onupdate=func.now())

class Suscripcion(Base):
    __tablename__ = "suscripciones"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    alumno_email = Column(String,  nullable=False)
    plan         = Column(String,  nullable=False)
    estado       = Column(String,  default="activa")
    pago_id      = Column(Integer, nullable=True)
    fecha_inicio = Column(DateTime, server_default=func.now())
    fecha_fin    = Column(DateTime, nullable=True)
    created_at   = Column(DateTime, server_default=func.now())