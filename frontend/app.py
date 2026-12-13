import os
from datetime import date

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# Adres backendu — lokalnie 127.0.0.1:8000, a w Docker Compose pobierze zmienną środowiskową API_URL (np. http://backend:8000)
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# Konfiguracja strony
st.set_page_config(page_title="Analiza Wydatków", page_icon="💸", layout="wide")


# Wczytanie danych z backendu FastAPI z cache'owaniem
@st.cache_data
def load_data() -> pd.DataFrame:
    try:
        response = requests.get(f"{API_URL}/expenses", timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        st.error(f"Nie udało się połączyć z backendem ({API_URL}): {exc}")
        return pd.DataFrame()

    if not data:
        return pd.DataFrame()

    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    # Pomocnicza kolumna z czytelną etykietą dla wykresów i filtrów
    df["expense_type"] = df["is_essential"].map({True: "Niezbędny", False: "Zachcianka"})
    return df


df = load_data()

# --- GŁÓWNY WIDOK: AKCJE (Dostępne zawsze, nawet gdy baza jest pusta) ---
st.title("💸 Dashboard Wydatków Osobistych")

action_col1, action_col2, action_col3 = st.columns(3)

# 1. Dodawanie nowego wydatku (POST /expense)
with action_col1:
    with st.expander("➕ Dodaj nowy wydatek"):
        with st.form("add_expense_form", clear_on_submit=True):
            exp_date = st.date_input("Data", value=date.today())
            store = st.text_input("Sklep", placeholder="np. Biedronka")
            category = st.text_input("Kategoria", placeholder="np. Groceries")
            amount = st.number_input("Kwota (zł)", min_value=0.01, step=0.01, format="%.2f")
            payment_method = st.text_input("Metoda płatności", placeholder="np. Card")
            is_recurring = st.selectbox("Wydatek cykliczny (is_recurring)", options=[False, True])
            is_essential = st.selectbox("Wydatek niezbędny (is_essential)", options=[True, False])

            submitted = st.form_submit_button("Zapisz wydatek")
            if submitted:
                payload = {
                    "date": exp_date.isoformat(),
                    "store": store.strip(),
                    "category": category.strip(),
                    "amount": float(amount),
                    "payment_method": payment_method.strip(),
                    "is_recurring": is_recurring,
                    "is_essential": is_essential,
                }
                try:
                    res = requests.post(f"{API_URL}/expense", json=payload, timeout=5)
                    if res.status_code == 201:
                        st.success("Wydatek zapisany w bazie danych!")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error(f"Błąd zapisu ({res.status_code}): {res.text}")
                except requests.RequestException as exc:
                    st.error(f"Błąd połączenia z API: {exc}")

# 2. Dynamiczny import pliku CSV (POST /import-csv)
with action_col2:
    with st.expander("📂 Zaimportuj plik CSV"):
        uploaded_file = st.file_uploader("Wybierz plik CSV", type=["csv"])
        if uploaded_file is not None and st.button("Wgraj CSV do bazy"):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
            try:
                res = requests.post(f"{API_URL}/import-csv", files=files, timeout=15)
                if res.status_code == 201:
                    st.success(res.json().get("message", "Zaimportowano pomyślnie!"))
                    st.cache_data.clear()
                    st.rerun()
                else:
                    st.error(f"Błąd importu ({res.status_code}): {res.text}")
            except requests.RequestException as exc:
                st.error(f"Błąd połączenia z API: {exc}")

# 3. Zarządzanie bazą: usuwanie pojedynczego rekordu i reset (DELETE)
with action_col3:
    with st.expander("🗑️ Usuń dane"):
        expense_id_to_delete = st.number_input("ID wydatku do usunięcia", min_value=1, step=1)
        if st.button("Usuń wydatek po ID"):
            try:
                res = requests.delete(f"{API_URL}/expenses/{int(expense_id_to_delete)}", timeout=5)
                if res.status_code == 200:
                    st.success(res.json().get("message", "Wydatek usunięty!"))
                    st.cache_data.clear()
                    st.rerun()
                elif res.status_code == 404:
                    st.warning(f"Nie znaleziono wydatku o ID {int(expense_id_to_delete)}.")
                else:
                    st.error(f"Błąd usuwania ({res.status_code}): {res.text}")
            except requests.RequestException as exc:
                st.error(f"Błąd połączenia z API: {exc}")

        st.divider()
        if st.button("Wyczyść całą bazę danych", type="primary"):
            try:
                res = requests.delete(f"{API_URL}/reset_database", timeout=5)
                if res.status_code == 200:
                    st.success(res.json().get("message", "Baza wyczyszczona!"))
                    st.cache_data.clear()
                    st.rerun()
                else:
                    st.error(f"Błąd resetu ({res.status_code}): {res.text}")
            except requests.RequestException as exc:
                st.error(f"Błąd połączenia z API: {exc}")

# Jeśli baza jest pusta, zatrzymujemy renderowanie filtrów i wykresów
if df.empty:
    st.info("Brak danych w bazie. Dodaj nowy wydatek lub zaimportuj plik CSV powyżej.")
    st.stop()

# --- PANEL BOCZNY (FILTRY) ---
st.sidebar.header("Filtry danych")

months = st.sidebar.multiselect(
    "Wybierz miesiąc:",
    options=sorted(df["month"].unique()),
    default=sorted(df["month"].unique()),
)

categories = st.sidebar.multiselect(
    "Wybierz kategorię:",
    options=sorted(df["category"].unique()),
    default=sorted(df["category"].unique()),
)

expense_types = st.sidebar.multiselect(
    "Typ wydatku:",
    options=df["expense_type"].unique(),
    default=df["expense_type"].unique(),
)

only_recurring = st.sidebar.checkbox("Pokaż tylko wydatki cykliczne", value=False)

# Filtrowanie DataFrame
df_filtered = df[
    (df["month"].isin(months))
    & (df["category"].isin(categories))
    & (df["expense_type"].isin(expense_types))
]

if only_recurring:
    df_filtered = df_filtered[df_filtered["is_recurring"] == True]

if df_filtered.empty:
    st.warning("Brak danych dla wybranych filtrów. Zmień ustawienia w panelu bocznym.")
    st.stop()

# 1. Karty z podsumowaniem (KPI)
col1, col2, col3, col4 = st.columns(4)
total_spent = df_filtered["amount"].sum()
avg_expense = df_filtered["amount"].mean()
tx_count = len(df_filtered)
recurring_spent = df_filtered[df_filtered["is_recurring"]]["amount"].sum()

col1.metric("Suma wydatków", f"{total_spent:,.2f} zł".replace(",", " "))
col2.metric("Liczba transakcji", tx_count)
col3.metric("Średnia transakcja", f"{avg_expense:,.2f} zł".replace(",", " "))
col4.metric("Wydatki cykliczne", f"{recurring_spent:,.2f} zł".replace(",", " "))

st.divider()

# 2. Wykresy: Kategorie i Typ wydatku
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Wydatki według kategorii")
    cat_df = df_filtered.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=True)
    fig_cat = px.bar(
        cat_df,
        x="amount",
        y="category",
        orientation="h",
        text_auto=".2f",
        color="amount",
        color_continuous_scale="Blues",
        labels={"amount": "Kwota (zł)", "category": "Kategoria"},
    )
    fig_cat.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_cat, use_container_width=True)

with right_col:
    st.subheader("Niezbędne vs. Zachcianki")
    type_df = df_filtered.groupby("expense_type", as_index=False)["amount"].sum()
    fig_type = px.pie(
        type_df,
        values="amount",
        names="expense_type",
        hole=0.45,
        color="expense_type",
        color_discrete_map={"Niezbędny": "#2E86C1", "Zachcianka": "#E67E22"},
    )
    fig_type.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_type, use_container_width=True)

# 3. Wykresy: Trend miesięczny i Metody płatności
col_m1, col_m2 = st.columns([2, 1])

with col_m1:
    st.subheader("Wydatki w poszczególnych miesiącach (z podziałem na typ)")
    month_df = df_filtered.groupby(["month", "expense_type"], as_index=False)["amount"].sum()
    fig_month = px.bar(
        month_df,
        x="month",
        y="amount",
        color="expense_type",
        barmode="group",
        text_auto=".0f",
        labels={"month": "Miesiąc", "amount": "Kwota (zł)", "expense_type": "Typ wydatku"},
        color_discrete_map={"Niezbędny": "#2E86C1", "Zachcianka": "#E67E22"},
    )
    st.plotly_chart(fig_month, use_container_width=True)

with col_m2:
    st.subheader("Metody płatności")
    pay_df = df_filtered.groupby("payment_method", as_index=False)["amount"].sum()
    fig_pay = px.pie(
        pay_df,
        values="amount",
        names="payment_method",
        labels={"payment_method": "Metoda", "amount": "Kwota (zł)"},
    )
    st.plotly_chart(fig_pay, use_container_width=True)

# 4. Tabela szczegółowa i Top Sklepy
st.divider()
tab1, tab2 = st.tabs(["📋 Tabela transakcji", "🏪 Top sklepy"])

with tab1:
    display_df = df_filtered.drop(columns=["month", "expense_type"]).sort_values("date", ascending=False)
    display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

with tab2:
    stores_df = (
        df_filtered.groupby("store", as_index=False)
        .agg(liczba_wizyt=("id", "count"), laczna_kwota=("amount", "sum"))
        .sort_values("laczna_kwota", ascending=False)
    )
    st.dataframe(stores_df, use_container_width=True, hide_index=True)