"""
FastAPI: прокси к HTTP-сервисам 1С.
uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from connector import Connector1C

connector = Connector1C()

app = FastAPI(title="1С Conditioner API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/")
def root():
    return {"service": "1С Conditioner API", "status": "ok"}


@app.get("/api/clients")
def clients():
    """Эндпоинт 1: Список клиентов"""
    try:
        return connector.get_clients()
    except Exception as e:
        raise HTTPException(502, f"Ошибка 1С: {e}")


@app.get("/api/orders")
def orders():
    """Эндпоинт 2: Все заявки"""
    try:
        return connector.get_orders()
    except Exception as e:
        raise HTTPException(502, f"Ошибка 1С: {e}")


@app.get("/api/orders_by_client")
def orders_by_client(client_id: str = Query(...)):
    """Эндпоинт 3: Заявки по клиенту"""
    try:
        return connector.get_orders_by_client(client_id)
    except Exception as e:
        raise HTTPException(502, f"Ошибка 1С: {e}")


@app.get("/api/order_details")
def order_details(order_id: str = Query(...)):
    """Эндпоинт 4: Детали заявки"""
    try:
        return connector.get_order_details(order_id)
    except Exception as e:
        raise HTTPException(502, f"Ошибка 1С: {e}")


@app.get("/api/history")
def history():
    """Эндпоинт 5: Данные для ML"""
    try:
        return connector.get_history()
    except Exception as e:
        raise HTTPException(502, f"Ошибка 1С: {e}")


@app.get("/api/health")
def health():
    try:
        clients = connector.get_clients()
        return {"status": "ok", "clients_count": len(clients)}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
