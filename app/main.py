from __future__ import annotations

from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Order
from .schemas import OrderResponse
from .services import fetch_orders_from_ecommerce, send_order_to_erp

app = FastAPI(title="Integrador ecommerce-ERP")
Base.metadata.create_all(bind=engine)


@app.get("/", response_class=HTMLResponse)
def ui() -> str:
    return """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Integrador Ecommerce ERP</title>
  <style>
    body { font-family: Segoe UI, sans-serif; margin: 0; background: #f4f7f8; }
    main { max-width: 920px; margin: 24px auto; background: #fff; border-radius: 10px; padding: 16px; }
    .actions { display: flex; gap: 8px; margin-bottom: 16px; }
    button { border: 0; border-radius: 8px; padding: 10px 14px; background: #166970; color: #fff; cursor: pointer; }
    button.secondary { background: #4d5f62; }
    table { width: 100%; border-collapse: collapse; }
    th, td { text-align: left; border-bottom: 1px solid #e7ecec; padding: 8px; }
    .pending { color: #ad6b00; font-weight: 600; }
    .synced { color: #10663f; font-weight: 600; }
  </style>
</head>
<body>
  <main>
    <h1>Integrador ecommerce ↔ ERP mock</h1>
    <p>Flujo: importar pedidos mock -> sincronizar al ERP -> revisar estados.</p>
    <div class="actions">
      <button onclick="runImport()">Importar pedidos mock</button>
      <button onclick="runSync()">Sincronizar pendientes</button>
      <button class="secondary" onclick="resetData()">Reset datos de prueba</button>
      <button class="secondary" onclick="loadOrders()">Actualizar tabla</button>
    </div>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Orden ecommerce</th>
          <th>Cliente</th>
          <th>Monto</th>
          <th>Estado</th>
        </tr>
      </thead>
      <tbody id="rows"></tbody>
    </table>
  </main>
  <script>
    async function runImport() {
      await fetch('/orders/import', { method: 'POST' });
      await loadOrders();
    }

    async function runSync() {
      await fetch('/orders/sync', { method: 'POST' });
      await loadOrders();
    }

    async function resetData() {
      await fetch('/orders/reset', { method: 'POST' });
      await loadOrders();
    }

    async function loadOrders() {
      const res = await fetch('/orders');
      const data = await res.json();
      const rows = document.getElementById('rows');
      rows.innerHTML = data.map((item) => `
        <tr>
          <td>${item.id}</td>
          <td>${item.ecommerce_order_id}</td>
          <td>${item.customer_name}</td>
          <td>$${item.total_amount}</td>
          <td class="${item.status}">${item.status}</td>
        </tr>
      `).join('');
    }

    loadOrders();
  </script>
</body>
</html>
"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/orders/import")
def import_orders(db: Session = Depends(get_db)) -> dict[str, int]:
    orders = fetch_orders_from_ecommerce()
    created = 0
    for row in orders:
        exists = db.scalar(select(Order).where(Order.ecommerce_order_id == row["ecommerce_order_id"]))
        if exists:
            continue
        db.add(Order(**row))
        created += 1
    db.commit()
    return {"imported": created}


@app.post("/orders/sync")
def sync_orders(db: Session = Depends(get_db)) -> dict[str, int]:
    pending_orders = db.scalars(select(Order).where(Order.status == "pending")).all()
    synced = 0
    for order in pending_orders:
        ok = send_order_to_erp(
            {
                "id": order.id,
                "ecommerce_order_id": order.ecommerce_order_id,
                "customer_name": order.customer_name,
                "total_amount": order.total_amount,
            }
        )
        if ok:
            order.status = "synced"
            synced += 1
    db.commit()
    return {"synced": synced}


@app.post("/orders/reset")
def reset_orders(db: Session = Depends(get_db)) -> dict[str, int]:
    deleted = db.execute(delete(Order)).rowcount or 0
    db.commit()
    return {"deleted": deleted}


@app.get("/orders", response_model=list[OrderResponse])
def list_orders(db: Session = Depends(get_db)) -> list[Order]:
    return db.scalars(select(Order).order_by(Order.id.asc())).all()
