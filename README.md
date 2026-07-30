# Payments & Subscriptions Service — Corvus Platform

Este microservicio pertenece a la plataforma **CORVUS**. Es el módulo encargado de la **procesamiento de pagos, suscripciones premium y facturación** para usuarios e instituciones.

---

## 🎯 Función en el Ecosistema CORVUS
* **Pasarela de Pagos:** Integración con MercadoPago API para cobrar suscripciones institucionales y usuarios.
* **Gestión de Planes:** Control de planes y estado de suscripciones (`suscripciones`, `pagos`).
* **Webhooks:** Recepción y procesamiento automático de notificaciones de pago confirmadas por MercadoPago.
* **Base de Datos Dedicada:** Opera sobre su base de datos PostgreSQL aislada **`pagos_db`**.

---

## ⚙️ Tecnologías
* **Lenguaje & Framework:** Python 3.10+, FastAPI, Uvicorn.
* **Pasarela de Pago:** MercadoPago SDK (`mercadopago`).
* **ORM:** SQLAlchemy.
* **Base de Datos:** PostgreSQL (`pagos_db`).

---

## 🛠️ Ejecución Local Independiente

### 1. Entorno Virtual & Dependencias
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Variables de Entorno
Crea un archivo `.env` basado en `.env.example`:
```env
PORT=8001
DATABASE_URL="postgresql://corvus_user:password@localhost:5432/pagos_db"
MERCADOPAGO_ACCESS_TOKEN="your_mercadopago_token"
```

### 3. Iniciar Servidor en Desarrollo
```bash
uvicorn src.main:app --reload --port 8001
```
Documentación OpenAPI Swagger en `http://localhost:8001/docs`.

---

## 🐳 Ejecución con Docker

```bash
docker build -t corvus-payments-service .
docker run -p 8001:8001 --env-file .env corvus-payments-service
```

---

## 🔗 Integración con la Orquestación de CORVUS
Orquestado a través de **`orchestration-back-corvus`** y enrutado mediante el API Gateway (`/api/v1/payments`).