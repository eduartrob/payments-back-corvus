from sqlalchemy.orm import Session
from src.models.pago import Pago, Suscripcion

class PagoRepository:

    def __init__(self, db: Session):
        self.db = db

    def crear(self, alumno_email: str, concepto: str,
              monto: float, metodo: str, user_id: str = None) -> Pago:
        pago = Pago(
            alumno_email = alumno_email,
            user_id      = user_id,
            concepto     = concepto,
            monto        = monto,
            metodo       = metodo,
            estado       = "pendiente",
        )
        self.db.add(pago)
        self.db.commit()
        self.db.refresh(pago)
        return pago

    def obtener_por_id(self, pago_id: int) -> Pago:
        return self.db.query(Pago).filter(Pago.id == pago_id).first()

    def obtener_por_email(self, email: str) -> list:
        return self.db.query(Pago).filter(Pago.alumno_email == email).all()

    def actualizar_estado(self, pago_id: int, estado: str,
                          mp_payment_id: str = None) -> Pago:
        pago = self.obtener_por_id(pago_id)
        if pago:
            pago.estado = estado
            if mp_payment_id:
                pago.mp_payment_id = mp_payment_id
            self.db.commit()
            self.db.refresh(pago)
        return pago

    def actualizar_preferencia(self, pago_id: int, preference_id: str,
                                url_pago: str, codigo_efectivo: str = None) -> Pago:
        pago = self.obtener_por_id(pago_id)
        if pago:
            pago.mp_preference_id = preference_id
            pago.url_pago         = url_pago
            if codigo_efectivo:
                pago.codigo_efectivo = codigo_efectivo
            self.db.commit()
            self.db.refresh(pago)
        return pago

    def eliminar(self, pago_id: int):
        pago = self.obtener_por_id(pago_id)
        if pago:
            self.db.delete(pago)
            self.db.commit()

class SuscripcionRepository:

    def __init__(self, db: Session):
        self.db = db

    def obtener_activa(self, email: str) -> Suscripcion:
        from datetime import datetime
        sub = self.db.query(Suscripcion).filter(
            Suscripcion.alumno_email == email,
            Suscripcion.estado       == "activa"
        ).first()
        if sub:
            if sub.fecha_fin and sub.fecha_fin < datetime.now():
                sub.estado = "expirada"
                self.db.commit()
                return None
        return sub

    def obtener_activas_batch(self, emails: list[str]) -> dict[str, bool]:
        from datetime import datetime
        now = datetime.now()
        subs = self.db.query(Suscripcion).filter(
            Suscripcion.alumno_email.in_(emails),
            Suscripcion.estado == "activa"
        ).all()
        
        result = {email: False for email in emails}
        for sub in subs:
            if sub.fecha_fin and sub.fecha_fin < now:
                sub.estado = "expirada"
            else:
                result[sub.alumno_email] = True
        self.db.commit()
        return result

    def cancelar_anteriores(self, email: str):
        subs = self.db.query(Suscripcion).filter(
            Suscripcion.alumno_email == email,
            Suscripcion.estado       == "activa"
        ).all()
        for s in subs:
            s.estado = "cancelada"
        self.db.commit()

    def crear(self, alumno_email: str, plan: str,
              pago_id: int, fecha_fin) -> Suscripcion:
        sub = Suscripcion(
            alumno_email = alumno_email,
            plan         = plan,
            estado       = "activa",
            pago_id      = pago_id,
            fecha_fin    = fecha_fin,
        )
        self.db.add(sub)
        self.db.commit()
        self.db.refresh(sub)
        return sub