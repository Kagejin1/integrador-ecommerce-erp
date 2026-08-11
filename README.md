# Integrador ecommerce <-> ERP mock (Python + PostgreSQL)

<!-- perfil:start -->
## Encaje con mi perfil (Backend / FullStack)
- Integracion de sistemas con API REST y persistencia transaccional.
- Orquestacion de sincronizacion entre ecommerce y ERP.
- Diseno backend orientado a procesos de negocio reales.

## Estado de documentacion
- README actualizado al 2026-03-13.
- Incluye requisitos, setup, ejecucion y rutas/endpoints clave del proyecto.
- Proximo paso tecnico: Agregar reintentos, idempotencia y trazabilidad de sincronizacion.

## Uso de IA (transparencia)
- Proyecto implementado y mantenido por Williams Rogel Vera.
- IA utilizada solo como apoyo puntual para ideacion, redaccion y verificacion tecnica.
- Decisiones de arquitectura, codigo final y validacion funcional realizadas por mi.
<!-- perfil:end -->

Servicio FastAPI funcional con datos de prueba, persistencia en PostgreSQL e interfaz web para importar/sincronizar pedidos.

## Requisitos
- Python 3.11+
- Docker (recomendado para levantar PostgreSQL)

## Datos de prueba
- `data/mock_orders.json`

## Levantar base de datos
```bash
docker compose up -d
```

## Levantar API + interfaz
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

## Interfaz
- URL: `http://localhost:8000`
- Acciones disponibles:
  - Importar pedidos mock
  - Sincronizar pendientes al ERP
  - Resetear datos de prueba

## Endpoints clave
- `GET /orders`
- `POST /orders/import`
- `POST /orders/sync`
- `POST /orders/reset`


