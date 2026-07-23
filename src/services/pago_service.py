from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from fastapi import HTTPException

from src.repositories.pago_repository import PagoRepository, SuscripcionRepository
from src.services.mercadopago_service import MercadoPagoService
from src.services import rabbitmq_publisher

METODOS_VALIDOS = ["tarjeta", "transferencia", "efectivo"]

class PagoService:

    def __init__(self, db: Session):
        self.db            = db
        self.repo          = PagoRepository(db)
        self.sub_repo      = SuscripcionRepository(db)
        self.mp_service    = MercadoPagoService()

    def crear_pago(self, alumno_email: str, concepto: str,
                   monto: float, metodo: str, user_id: str = None):
        if metodo not in METODOS_VALIDOS:
            raise HTTPException(400, f"Método inválido. Usa: {', '.join(METODOS_VALIDOS)}")

        # 1. Guardar en BD
        pago = self.repo.crear(alumno_email, concepto, monto, metodo, user_id=user_id)

        # 2. Crear preferencia en MercadoPago
        try:
            preferencia = self.mp_service.crear_preferencia(
                concepto  = concepto,
                monto     = monto,
                metodo    = metodo,
                email     = alumno_email,
                pago_id   = pago.id,
            )
            
            if not preferencia or "error" in preferencia or "init_point" not in preferencia:
                error_msg = preferencia.get("message") if preferencia else "Respuesta vacía de MercadoPago"
                raise ValueError(error_msg)

            codigo = preferencia.get("id") if metodo == "efectivo" else None
            pago   = self.repo.actualizar_preferencia(
                pago_id         = pago.id,
                preference_id   = preferencia.get("id"),
                url_pago        = preferencia.get("init_point"),
                codigo_efectivo = codigo,
            )
        except HTTPException:
            raise
        except ValueError as e:
            self.repo.eliminar(pago.id)
            raise HTTPException(400, f"Error al crear preferencia: {str(e)}")
        except Exception as e:
            self.repo.eliminar(pago.id)
            raise HTTPException(500, f"Error en MercadoPago: {str(e)}")

        return pago

    def obtener_pago(self, pago_id: int):
        pago = self.repo.obtener_por_id(pago_id)
        if not pago:
            raise HTTPException(404, "Pago no encontrado")
        return pago

    def pagos_por_email(self, email: str):
        return self.repo.obtener_por_email(email)

    def procesar_webhook(self, payment_id: str):
        try:
            mp_pago      = self.mp_service.obtener_pago(payment_id)
            external_ref = mp_pago.get("external_reference")
            estado_mp    = mp_pago.get("status")

            estado_map = {
                "approved":   "aprobado",
                "rejected":   "rechazado",
                "cancelled":  "cancelado",
                "in_process": "en_proceso",
                "pending":    "pendiente",
            }
            nuevo_estado = estado_map.get(estado_mp, "pendiente")

            if external_ref:
                pago = self.repo.actualizar_estado(
                    int(external_ref), nuevo_estado, str(payment_id)
                )
                if nuevo_estado == "aprobado" and pago:
                    self._activar_suscripcion(pago)
                    # Publicar evento en RabbitMQ para notificar a otros servicios
                    if pago.user_id:
                        rabbitmq_publisher.publish_subscription_purchased(
                            user_id   = pago.user_id,
                            email     = pago.alumno_email,
                            plan_name = "Pro Mensual",
                        )
                    else:
                        print(f"⚠️ Pago {pago.id} aprobado sin user_id — notificación Push no enviada")

            print(f"✅ Pago {external_ref} → {nuevo_estado}")

        except Exception as e:
            print(f"⚠️ Error webhook: {e}")

    def verificar_suscripcion(self, email: str):
        sub = self.sub_repo.obtener_activa(email)
        return {
            "email":  email,
            "activa": sub is not None,
            "plan":   sub.plan      if sub else None,
            "vence":  sub.fecha_fin if sub else None,
        }

    def verificar_suscripciones_batch(self, emails: list[str]) -> dict[str, bool]:
        return self.sub_repo.obtener_activas_batch(emails)

    def _activar_suscripcion(self, pago):
        self.sub_repo.cancelar_anteriores(pago.alumno_email)
        dias     = 365 if "anual" in pago.concepto.lower() else 30
        plan     = "pro_anual" if dias == 365 else "pro_mensual"
        fecha_fin = datetime.now() + timedelta(days=dias)
        self.sub_repo.crear(pago.alumno_email, plan, pago.id, fecha_fin)
        print(f"✅ Suscripción {plan} activada para {pago.alumno_email}")