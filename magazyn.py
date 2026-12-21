%%writefile magazyn.py
import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu (wariant: Elektronika użytkowa)."""
    rng = random.Random(seed)
    produkty = [
        "Monitor 27 cali",
        "Klawiatura mechaniczna",
        "Mysz bezprzewodowa",
        "Słuchawki ANC",
        "Kamera internetowa 4K",
        "Stacja dokująca USB-C",
        "Dysk zewnętrzny SSD 1TB",
    ]
    # Losujemy początkowe stany magazynowe od 0 do 25 sztuk
    dane = [{"nazwa": p, "liczba": rng.randint(0, 25)} for p in produkty]
    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dodaje nowy towar do tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba przyjmowanych sztuk musi być większa od 0.")

    nowy_df = df.copy()
    # Szukamy towaru bez względu na wielkość liter
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Bezpieczne przypisanie zgodne z pandas 3.x (bez chained indexing)
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_czysta, "liczba": int(n)}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru. Zgłasza ValueError przy braku towaru lub zbyt małym stanie."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba wydawanych sztuk musi być większa od 0.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czysta}' nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nazwa_czysta}' na stanie (dostępne: {aktualny_stan} szt., żądano: {n} szt.)."
        )

    # Aktualizujemy stan; przy 0 towar zostaje w tabeli
    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df
