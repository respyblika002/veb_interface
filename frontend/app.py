"""
Streamlit UI: 5 таблиц — по одной на каждый эндпоинт 1С.
streamlit run frontend/app.py --server.port 8501
"""

import streamlit as st
import requests
import pandas as pd

API = "http://localhost:8000/api"

st.set_page_config(page_title="1С Кондиционеры — Данные", page_icon="❄️", layout="wide")
st.title("❄️ Данные из 1С: Кондиционеры")

# --- Проверка бэкенда ---
try:
    health = requests.get(f"{API}/health", timeout=3).json()
    if health["status"] == "ok":
        st.sidebar.success(f"✅ 1С подключена ({health['clients_count']} клиентов)")
    else:
        st.sidebar.error(f"❌ Ошибка 1С: {health.get('detail')}")
except Exception:
    st.error("❌ Бэкенд недоступен. Запусти: `cd backend && uvicorn main:app --port 8000`")
    st.stop()


def safe_dataframe(data):
    if not data:
        return None
    if isinstance(data, list):
        if len(data) == 0:
            return None
        if isinstance(data[0], dict):
            return pd.DataFrame(data)
        return pd.DataFrame(data, columns=["value"])
    if isinstance(data, dict):
        return pd.DataFrame([data])
    return None


def show_data(data):
    df = safe_dataframe(data)
    if df is not None and len(df) > 0:
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"Всего: {len(df)}")
    elif data:
        st.json(data)
    else:
        st.info("Нет данных")


def get_field(obj, *keys):
    """Получить значение по одному из возможных ключей."""
    for k in keys:
        if k in obj:
            return obj[k]
    return "?"


# ============================================================
# 1. Клиенты
# ============================================================

st.header("1. 📋 Клиенты")
clients_data = []
try:
    clients_data = requests.get(f"{API}/clients", timeout=10).json()
    show_data(clients_data)
except Exception as e:
    st.error(f"Ошибка: {e}")

st.divider()

# ============================================================
# 2. Все заявки
# ============================================================

st.header("2. 📦 Все заявки")
orders_data = []
try:
    orders_data = requests.get(f"{API}/orders", timeout=10).json()
    show_data(orders_data)
except Exception as e:
    st.error(f"Ошибка: {e}")

st.divider()

# ============================================================
# 3. Заявки по клиенту
# ============================================================

st.header("3. 👤 Заявки по клиенту")

if clients_data and isinstance(clients_data, list) and len(clients_data) > 0:
    options = {}
    for c in clients_data:
        cid = str(get_field(c, "id", "Ref_Key", "code"))
        cname = str(get_field(c, "name", "Наименование"))
        options[cid] = cname

    selected_client = st.selectbox("Выберите клиента", options.keys(),
                                   format_func=lambda x: options[x], key="cs")

    if st.button("Загрузить заявки клиента"):
        try:
            data = requests.get(f"{API}/orders_by_client",
                                params={"client_id": selected_client}, timeout=10).json()
            show_data(data)
        except Exception as e:
            st.error(f"Ошибка: {e}")

st.divider()

# ============================================================
# 4. Детали заявки
# ============================================================

st.header("4. 🔍 Детали заявки")

if orders_data and isinstance(orders_data, list) and len(orders_data) > 0:
    order_opts = {}
    for o in orders_data:
        oid = str(get_field(o, "id", "Ref_Key"))
        num = get_field(o, "number", "Номер", "number")
        cli = get_field(o, "client", "Клиент")
        dat = str(get_field(o, "date", "Дата"))[:10]
        order_opts[oid] = f"No{num} - {cli} ({dat})"

    selected_order = st.selectbox("Выберите заявку", order_opts.keys(),
                                  format_func=lambda x: order_opts[x], key="os")

    if st.button("Загрузить детали"):
        try:
            details = requests.get(f"{API}/order_details",
                                   params={"order_id": selected_order}, timeout=10).json()

            if isinstance(details, dict):
                items = details.pop("items", None)
                st.subheader("Реквизиты")
                st.json(details)
                if items:
                    st.subheader("Табличная часть (товары)")
                    show_data(items)
            else:
                st.json(details)
        except Exception as e:
            st.error(f"Ошибка: {e}")

st.divider()

# ============================================================
# 5. История для ML
# ============================================================

st.header("5. 📊 История (данные для ML)")

if st.button("Загрузить историю"):
    try:
        data = requests.get(f"{API}/history", timeout=10).json()
        show_data(data)
        df = safe_dataframe(data)
        if df is not None:
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Скачать CSV", csv, "history_1c.csv", "text/csv")
    except Exception as e:
        st.error(f"Ошибка: {e}")
