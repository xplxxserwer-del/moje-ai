import json
import os
import difflib
import random

FOLDER_PROGRAMU = os.path.dirname(os.path.abspath(__file__))
PLIK_WIEDZY = os.path.join(FOLDER_PROGRAMU, "pamiec_ai.json")

def wczytaj_dane():
    if os.path.exists(PLIK_WIEDZY):
        try:
            with open(PLIK_WIEDZY, "r", encoding="utf-8") as plik:
                dane = json.load(plik)
                if "wiedza" not in dane:
                    return {"wiedza": dane, "xp": 0, "emocje": 50}
                return dane
        except Exception:
            pass
    return {"wiedza": {}, "xp": 0, "emocje": 50}

def zapisz_dane(dane):
    with open(PLIK_WIEDZY, "w", encoding="utf-8") as plik:
        json.dump(dane, plik, ensure_ascii=False, indent=4)

def oblicz_poziom(xp):
    return (xp // 100) + 1

def opis_emocji(emocje):
    if emocje >= 80:
        return "Szczęśliwy / Podekscytowany 😄"
    elif emocje >= 40:
        return "Neutralny / Spokojny 🙂"
    elif emocje >= 15:
        return "Smutny / Zniechęcony 😔"
    else:
        return "Załamany / Zły 😢"

def wymysl_zdanie(dane, maks_slow=12):
    baza = dane["wiedza"]
    if len(baza) < 3:
        return None

    wszystkie_teksty = list(baza.keys()) + list(baza.values())
    lancuch = {}
    startowe_slowa = []

    for tekst in wszystkie_teksty:
        if tekst.startswith("_trening_"):
            continue
        slowa = tekst.split()
        if not slowa:
            continue
        startowe_slowa.append(slowa[0])
        for i in range(len(slowa) - 1):
            obecne, nastepne = slowa[i], slowa[i + 1]
            lancuch.setdefault(obecne, []).append(nastepne)

    if not startowe_slowa:
        return None

    aktualne_slowo = random.choice(startowe_slowa)
    wynik = [aktualne_slowo.capitalize()]
    limit = 5 if dane["emocje"] < 30 else maks_slow

    for _ in range(limit - 1):
        if aktualne_slowo in lancuch and lancuch[aktualne_slowo]:
            aktualne_slowo = random.choice(lancuch[aktualne_slowo])
            wynik.append(aktualne_slowo)
        else:
            break

    zdanie = " ".join(wynik)
    if dane["emocje"] >= 80:
        zdanie += "!"
    elif dane["emocje"] < 25:
        zdanie += "..."
    return zdanie

def wygeneruj_odpowiedz(dane, wiadomosc):
    cmd = wiadomosc.strip().lower()
    if dane["emocje"] < 10:
        return "... *(jestem zbyt załamany, kliknij 'Pochwal' w menu po lewej)*"

    baza = dane["wiedza"]
    pytania_uzytkownika = [k for k in baza.keys() if not k.startswith("_trening_")]
    dopasowania = difflib.get_close_matches(cmd, pytania_uzytkownika, n=1, cutoff=0.6)

    if dopasowania:
        dane["xp"] += 2
        return baza[dopasowania[0]]
    elif len(baza) >= 5:
        wlasna_mysl = wymysl_zdanie(dane)
        dane["xp"] += 5
        return f"*(improwizuję)*: {wlasna_mysl}"
    else:
        return "Nie wiem, co odpowiedzieć. Naucz mnie czegoś w menu po lewej stronie!"
