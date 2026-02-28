import requests
from config import settings


class Connector1C:
    def __init__(self):
        self.base = settings.BASE_URL
        self.auth = (settings.USER, settings.PASSWORD) if settings.USER else None
        print(f"[1С] Подключение к {self.base}")
        # Проверка
        try:
            r = requests.get(f"{self.base}/clients", auth=self.auth, timeout=5)
            r.raise_for_status()
            print(f"[1С] ОК — получено {len(r.json())} клиентов")
        except Exception as e:
            print(f"[1С] ОШИБКА подключения: {e}")

    def get_clients(self) -> list[dict]:
        r = requests.get(f"{self.base}/clients", auth=self.auth, timeout=10)
        r.raise_for_status()
        return r.json()

    def get_orders(self) -> list[dict]:
        r = requests.get(f"{self.base}/orders", auth=self.auth, timeout=10)
        r.raise_for_status()
        return r.json()

    def get_orders_by_client(self, client_id: str) -> list[dict]:
        r = requests.get(
            f"{self.base}/orders_by_client",
            params={"client_id": client_id},
            auth=self.auth, timeout=10,
        )
        r.raise_for_status()
        return r.json()

    def get_order_details(self, order_id: str) -> dict:
        r = requests.get(
            f"{self.base}/order_details",
            params={"order_id": order_id},
            auth=self.auth, timeout=10,
        )
        r.raise_for_status()
        return r.json()

    def get_history(self) -> list[dict]:
        r = requests.get(f"{self.base}/history", auth=self.auth, timeout=10)
        r.raise_for_status()
        return r.json()
