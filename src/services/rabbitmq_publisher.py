import pika
import json
import os
import threading
from datetime import datetime

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672")
EXCHANGE     = "corvus_events"

_connection = None
_channel    = None
_lock       = threading.Lock()

def _get_channel():
    global _connection, _channel
    with _lock:
        try:
            if _channel and _channel.is_open:
                return _channel
            params = pika.URLParameters(RABBITMQ_URL)
            params.heartbeat = 60
            _connection = pika.BlockingConnection(params)
            _channel = _connection.channel()
            _channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
            print("✅ Conectado a RabbitMQ (Pagos)")
            return _channel
        except Exception as e:
            print(f"⚠️ RabbitMQ no disponible: {e}")
            return None


def publish_subscription_purchased(user_id: str, email: str, plan_name: str):
    """Publica el evento cuando se aprueba un pago → activa suscripción Pro."""
    _publish("payments.subscription.purchased", {
        "userId":   user_id,
        "email":    email,
        "planName": plan_name,
        "action":   "purchased",
        "timestamp": datetime.utcnow().isoformat(),
    })


def _publish(routing_key: str, payload: dict):
    try:
        ch = _get_channel()
        if ch is None:
            print(f"⚠️ Sin canal RabbitMQ — evento {routing_key} no publicado")
            return
        ch.basic_publish(
            exchange=EXCHANGE,
            routing_key=routing_key,
            body=json.dumps(payload),
            properties=pika.BasicProperties(delivery_mode=2),  # persistent
        )
        print(f"📤 Evento publicado: {routing_key} → {payload.get('email', '')}")
    except Exception as e:
        print(f"❌ Error publicando evento {routing_key}: {e}")
