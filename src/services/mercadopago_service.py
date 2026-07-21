import mercadopago
from dotenv import load_dotenv
import os

load_dotenv()

class MercadoPagoService:

    def __init__(self):
        self.sdk      = mercadopago.SDK(os.getenv("MP_ACCESS_TOKEN"))
        self.base_url = os.getenv("BASE_URL", "http://localhost:8001")

    def crear_preferencia(self, concepto: str, monto: float,
                          metodo: str, email: str, pago_id: int) -> dict:

        excluir = []
        if metodo == "tarjeta":
            excluir = [{"id": "ticket"}, {"id": "atm"}, {"id": "bank_transfer"}]
        elif metodo == "efectivo":
            excluir = [{"id": "credit_card"}, {"id": "debit_card"}, {"id": "bank_transfer"}]
        elif metodo == "transferencia":
            excluir = [{"id": "credit_card"}, {"id": "debit_card"}, {"id": "ticket"}]       

        data = {
            "items": [{
                "title":       concepto,
                "quantity":    1,
                "unit_price":  float(monto),
                "currency_id": "MXN",
            }],
            "payer": {"email": email},
            "payment_methods": {"excluded_payment_types": excluir},
            "back_urls": {
                "success": f"{self.base_url}/pagos/resultado?estado=aprobado&id={pago_id}",
                "failure": f"{self.base_url}/pagos/resultado?estado=rechazado&id={pago_id}",
                "pending": f"{self.base_url}/pagos/resultado?estado=pendiente&id={pago_id}",
            },
            "notification_url":  f"{self.base_url}/pagos/webhook",
            #"auto_return":        "approved",
            "external_reference": str(pago_id),
        }

        result = self.sdk.preference().create(data)
        return result["response"]

    def obtener_pago(self, payment_id: str) -> dict:
        result = self.sdk.payment().get(payment_id)
        return result["response"]