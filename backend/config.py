import os

class Settings:
    # Адрес HTTP-сервиса 1С
    BASE_URL = os.getenv("ODATA_BASE", "http://localhost/conditioner/hs/risk")
    USER = os.getenv("ODATA_USER", "")       # если в 1С есть авторизация
    PASSWORD = os.getenv("ODATA_PASS", "")

settings = Settings()
