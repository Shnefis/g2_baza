import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", page_icon="📦")

# Przełącznik motywu świątecznego
motyw_swiateczny = st.toggle("🎄 Motyw świąteczny", value=False)

if motyw_swiateczny:
    st.markdown(
        """
        <style>
        /* Głębokie świąteczne tło z zielono-czerwonym gradientem */
        .stApp {
            background: linear-gradient(135deg, #0b2e1b 0%, #164a2e 55%, #4a1218 100%);
            color: #ffffff;
        }
        /* Półprzezroczyste karty dla formularza i kontenerów */
        [data-testid="stForm"], [data-testid="stMetric"] {
            background-color: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 215, 0, 0.35);
            border-radius: 12px;
            padding: 16px;
        }
        /* Kolor tekstu etykiet i nagłówków w trybie świątecznym */
        .stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp p {
            color: #fdfbf7 !important;
        }
        /* Wyraźny kontrast dla alertów (warning, error, success) */
        [data-testid="stAlert"] {
            background-color: rgba(20, 25, 22, 0.85) !important;
            border: 1px solid #ffd700 !important;
            border-radius: 10px;
        }
        [data-testid="stAlert"] p, [data-testid="stAlert"] strong {
            color: #ffe885 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.snow()
    st.title("🎅 System Zarządzania Magazynem (Edycja Świąteczna)")
else:
    st.title("📦 System Zarządzania Magazynem (Etap 1)")

st.caption("Dane przechowywane wyłącznie w pamięci sesji (bez zapisu do pliku i bazy danych).")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych
with st.form("formularz_magazynowy", clear_on_submit=True):
    st.subheader("Nowa operacja magazynowa")
    col1, col2, col3 = st.columns([3, 1, 2])

    with col1:
        towar = st.text_input("Towar", placeholder="np. Monitor 27 cali")
    with col2:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col3:
        operacja = st.selectbox("Operacja", ["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Wykonaj operację")

# Obsługa kliknięcia przycisku w formularzu
if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(st.session_state["towary"], towar, int(ilosc))
            st.success(f"Przyjęto na stan: {towar.strip()} ({int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(st.session_state["towary"], towar, int(ilosc))
            st.success(f"Wydano z magazynu: {towar.strip()} ({int(ilosc)} szt.).")
    except ValueError as blad:
        st.error(str(blad))

st.divider()

# Dodatkowa funkcja: podsumowanie liczbowe i alert niskiego stanu (< 5 szt.)
df_aktualny = st.session_state["towary"]
suma_sztuk = int(df_aktualny["liczba"].sum())
liczba_pozycji = len(df_aktualny)

m1, m2 = st.columns(2)
m1.metric("Liczba pozycji asortymentowych", liczba_pozycji)
m2.metric("Łączna liczba sztuk w magazynie", suma_sztuk)

niskie_stany = df_aktualny[df_aktualny["liczba"] < 5]
if not niskie_stany.empty:
    lista_brakow = ", ".join(
        f"{wiersz['nazwa']} ({wiersz['liczba']} szt.)" for _, wiersz in niskie_stany.iterrows()
    )
    st.warning(f"⚠️ **Alert niskiego stanu (mniej niż 5 szt.):** {lista_brakow}")

# Tabela ze stanem magazynu
st.subheader("Aktualny stan magazynu")
st.dataframe(df_aktualny, use_container_width=True, hide_index=True)
