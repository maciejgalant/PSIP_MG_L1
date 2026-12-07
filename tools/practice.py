"""Ćwiczenia do obrony. Najpierw spróbuj sam, potem porównaj proste rozwiązania."""


def co_druga_wspak() -> list[int]:
    """Od 10 do 1, parzyste: pętla + filtrowanie."""
    wynik = []
    for liczba in range(10, 0, -1):  # 10 jest w zakresie, 0 już nie.
        if liczba % 2 == 0:        # Reszta 0 oznacza liczbę parzystą.
            wynik.append(liczba)
    return wynik


def nieparzyste_wspak() -> list[int]:
    """Inna interpretacja: wybierz 1, 3, 5, 7, 9, a potem odwróć."""
    wynik = []
    for liczba in range(9, 0, -2):
        wynik.append(liczba)
    return wynik


def filtruj_wspak(liczby: list[int], dzielnik: int) -> list[int]:
    if dzielnik == 0:
        raise ValueError("Dzielnik nie może być zerem")
    wynik = []
    for liczba in reversed(liczby):
        if liczba % dzielnik == 0:
            wynik.append(liczba)
    return wynik


def suma_dodatnich(liczby: list[float]) -> float:
    suma = 0
    for liczba in liczby:
        if liczba > 0:
            suma += liczba
    return suma


def licz_klasy(obiekty: list[dict]) -> dict:
    """Przykład z projektu: ile komórek należy do każdej klasy IOP?"""
    wynik = {}
    for obiekt in obiekty:
        klasa = obiekt.get("iop_klasa")
        if klasa is not None:
            wynik[klasa] = wynik.get(klasa, 0) + 1
    return wynik


def wybierz_przejezdne(obiekty: list[dict], prog: float = 0.6) -> list[dict]:
    wynik = []
    for obiekt in obiekty:
        wartosc = obiekt.get("iop_norm")
        if wartosc is not None and wartosc >= prog:
            wynik.append(obiekt)
    return wynik


def normalizuj(wartosci: list[float]) -> list[float]:
    if not wartosci:
        return []
    minimum, maksimum = min(wartosci), max(wartosci)
    wynik = []
    for wartosc in wartosci:
        if maksimum == minimum:
            wynik.append(0.0)
        else:
            wynik.append((wartosc - minimum) / (maksimum - minimum))
    return wynik


if __name__ == "__main__":
    print("Parzyste wspak:", co_druga_wspak())
    print("Nieparzyste wspak:", nieparzyste_wspak())
    print("Podzielne przez 3:", filtruj_wspak(list(range(1, 11)), 3))
    print("Normalizacja:", normalizuj([10, 20, 30]))
