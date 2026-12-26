import streamlit as st
from silnik_ai import (
    wczytaj_dane,
    zapisz_dane,
    oblicz_poziom,
    opis_emocji,
    wymysl_zdanie,
    wygeneruj_odpowiedz,
)

# --- KONFIGURACJA STRONY ---
st.set_page_config(page_title="Moje AI - XP & Emocje", page_icon="🤖", layout="centered")

# --- INICJALIZACJA STANU ---
if "dane" not in st.session_state:
    st.session_state.dane = wczytaj_dane()

if "historia" not in st.session_state:
    st.session_state.historia = []

dane = st.session_state.dane

# --- PANEL BOCZNY ---
with st.sidebar:
    st.header("📊 Status AI")
    poziom = oblicz_poziom(dane["xp"])
    xp_obecny_poziom = dane["xp"] % 100
    
    st.metric("Poziom AI", f"Lvl {poziom}", f"{dane['xp']} XP łącznie")
    st.progress(xp_obecny_poziom / 100, text=f"Do następnego poziomu: {100 - xp_obecny_poziom} XP")
    
    st.divider()
    st.subheader("❤️ Emocje")
    st.write(opis_emocji(dane["emocje"]))
    st.progress(dane["emocje"] / 100, text=f"{dane['emocje']}/100")
    
    col1, col2 = st.columns(2)
    if col1.button("👍 Pochwal", use_container_width=True):
        dane["emocje"] = min(100, dane["emocje"] + 15)
        dane["xp"] += 10
        zapisz_dane(dane)
        st.rerun()
        
    if col2.button("👎 Skrytykuj", use_container_width=True):
        dane["emocje"] = max(0, dane["emocje"] - 20)
        dane["xp"] = max(0, dane["xp"] - 5)
        zapisz_dane(dane)
        st.rerun()

    st.divider()
    st.subheader("🧠 Naucz nową reakcję")
    with st.form("formularz_nauki", clear_on_submit=True):
        nowe_pytanie = st.text_input("Gdy napiszę:")
        nowa_odpowiedz = st.text_input("Odpowiedz:")
        if st.form_submit_button("Zapisz w pamięci"):
            if dane["emocje"] < 10:
                st.error("AI jest zbyt załamane! Pochwal je najpierw.")
            elif nowe_pytanie and nowa_odpowiedz:
                dane["wiedza"][nowe_pytanie.strip().lower()] = nowa_odpowiedz.strip()
                dane["xp"] += 20
                dane["emocje"] = min(100, dane["emocje"] + 5)
                zapisz_dane(dane)
                st.success("Zapamiętane! (+20 XP)")
                st.rerun()

    st.subheader("📚 Wczytaj tekst")
    with st.form("formularz_treningu", clear_on_submit=True):
        tekst_treningowy = st.text_area("Wklej tekst do analizy słów:")
        if st.form_submit_button("Trenuj na tekście"):
            if tekst_treningowy.strip():
                klucz = f"_trening_{len(dane['wiedza'])}"
                dane["wiedza"][klucz] = tekst_treningowy.strip()
                dane["xp"] += 15
                zapisz_dane(dane)
                st.success("Przeanalizowano! (+15 XP)")
                st.rerun()

    st.divider()
    st.caption(f"Znane zasady/teksty: {len(dane['wiedza'])}")
    if st.button("🗑️ Resetuj pamięć AI", type="secondary"):
        st.session_state.dane = {"wiedza": {}, "xp": 0, "emocje": 50}
        st.session_state.historia = []
        zapisz_dane(st.session_state.dane)
        st.rerun()

# --- GŁÓWNE OKNO CZATU ---
st.title("🤖 Moje AI")

if st.button("🎲 Wymyśl losowe zdanie"):
    zdanie = wymysl_zdanie(dane)
    if zdanie:
        dane["xp"] += 10
        zapisz_dane(dane)
        st.session_state.historia.append(("assistant", f"*(wymyślone)*: {zdanie}"))
        st.rerun()
    else:
        st.warning("Znam za mało słów. Naucz mnie czegoś w panelu po lewej!")

for rola, tresc in st.session_state.historia:
    with st.chat_message(rola):
        st.write(tresc)

if wiadomosc := st.chat_input("Napisz coś do swojego AI..."):
    st.session_state.historia.append(("user", wiadomosc))
    odpowiedz_ai = wygeneruj_odpowiedz(dane, wiadomosc)
    zapisz_dane(dane)
    st.session_state.historia.append(("assistant", odpowiedz_ai))
    st.rerun()
