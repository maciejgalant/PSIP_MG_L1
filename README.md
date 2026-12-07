# PSIP GIS — H3 i analiza przejezdności terenu

Desktopowy GIS w Tkinter dla powiatu kutnowskiego: warstwy SHP i H3 z PostGIS,
analiza wag IOP, wyszukiwanie, pomiar, edycja punktów i eksport PDF.

## Uruchomienie

Python 3.11 z Tkinter; GUI nie wymaga pakietów z pip:

    py -3.11 gui/gis_app.py

Utwórz własne konto lokalne i kliknij **Demo IOP**. Zapis rzeczywistych danych QA
zawiera 236 komórek R7 i działa bez bazy oraz internetu. Suwaki liczą w pamięci.
Instalator i portable: [GitHub Releases](https://github.com/maciejgalant/PSIP_MG_L1/releases).
EXE zawiera Pythona i Tkinter. PostGIS i model Qwen to osobne usługi.

## Materiały do obrony

- [Scenariusz, mapa kodu i ćwiczenia](docs/obrona.html) — pobierz i otwórz lokalnie.
- [84 fiszki offline](docs/fiszki.html) — kategorie, losowanie i zapisywanie postępu.
- [Import Quizlet / Anki](docs/fiszki-import.txt) — UTF-8, tabulator.
- [Ćwiczenia Python](tools/practice.py) — pętla, filtr, słowniki i normalizacja.
- [Pomiary Qwena](docs/qwen-benchmark.json) — trzy zadania i oczekiwane wyniki.

## Struktura

| Moduł | Odpowiedzialność |
|---|---|
| gui/gis_app.py | GisApp: cykl życia; GisWindow: główne okno i warstwy |
| gui/layers.py | Feature, Layer, Style i odczyt danych do modelu mapy |
| gui/map_canvas.py | Metry ↔ piksele, rysowanie, zoom i mysz |
| gui/dialogs.py | Okna operacji; AnalysisDialog.recompute: analiza IOP w pamięci |
| gui/crs.py | Układy 4326, 2180 i 3857 |
| gui/auth.py | Lokalne konta, sól i PBKDF2-HMAC-SHA256 |
| gui/shapefile_io.py | Odczyt SHP/DBF i zapis punktów |
| gui/psip_common.py | Docker/psql, wagi, klasy i kolejka zadań |
| app/ | Import BDOT, generowanie H3, agregacja i IOP w kontenerze Python |
| data/, docker/ | Granica i dane demo; środowiska PostGIS i Python |
| tests/, packaging/, tools/ | Testy, budowanie wydania i narzędzia do nauki |

Przepływ: granica → H3 → import BDOT → agregacja → IOP → Feature/Layer → mapa.
IOP: min-max kryteriów osobno dla R7/R8/R9, suma z wagami IVRF, normalizacja sumy,
pięć klas. Wynik jest względny i zależy od danych oraz wag.

## Baza i pełny pipeline

Odczyt istniejącej bazy QA — PowerShell w katalogu projektu:

    $env:PSIP_DB_CONTAINER = 'remote-db-env-qa-postgis-1'
    py -3.11 gui/gis_app.py

Wybierz H3 z PostGIS. Zmienna umożliwia odczyt; przeliczenie wykonuj we właściwym
środowisku Python tej bazy. Bez zmiennej program korzysta z lokalnego Compose:

    docker compose -f docker-compose-local.yml up -d --build
    docker compose -f docker-compose-local.yml exec python python /app/h3_generator.py
    docker compose -f docker-compose-local.yml exec python python /app/load.py

BDOT wymaga własnych danych wejściowych; patrz app/load_bdot.py. Kolejne kroki:
aggregate_h3.py oraz compute_iop.py. Nie usuwaj istniejących wolumenów do zwykłego startu.
Porty: test 5444, QA 5445, main 5446; lokalnie 5447.
Konta: źródła gui/users.json (ignorowany w Git), EXE %LOCALAPPDATA%/PSIP GIS/users.json.
PSIP_USERS_FILE nadpisuje lokalizację. Logowanie nie zastępuje uprawnień systemowych.

## Git workflow

    feature/* → env-test → env-qa → main → tag v1.0.0

Osobny PR i merge commit na każdą promocję; bez przepisywania historii.
CI uruchamia testy przy PR i zmianach gałęzi środowisk. Start Remote Database jest
ręczny, aby promocja kodu nie powodowała niezamierzonego przeliczania bazy.

    git log --graph --oneline --decorate --all
    git log --graph --oneline --decorate --simplify-by-decoration main origin/env-qa origin/env-test origin/feature/defense-preparation

## Lokalny Qwen

Ollama i [Qwen2.5-Coder 3B](https://ollama.com/library/qwen2.5-coder:3b):

    ollama pull qwen2.5-coder:3b
    py -3.11 tools/local_tutor.py

W EXE: PSIP-Qwen.exe. API wyłącznie 127.0.0.1:11434; kontekst 4096, temperatura 0.1,
maksymalnie 600 tokenów, keep_alive 30 minut. Rozgrzej model przed obroną.
Kontrola AST wykrywa złą składnię i brak jawnych for/if, gdy wymagane; jedna ponowna
próba poprawia odpowiedź. Klient nie wykonuje odpowiedzi ani nie zmienia plików.
Wynik i przypadki brzegowe sprawdza użytkownik. To trener Qwen, nie OpenAI Codex.

## Testy i budowanie Windows

    py -3.11 -m unittest discover -s tests -v
    py -3.11 -m compileall -q app gui tools tests
    py -3.11 gui/gis_app.py --smoke-test build/source-smoke.json
    py -3.11 -m venv .venv
    .venv\Scripts\python -m pip install -r packaging/requirements-build.txt
    .\packaging\build_windows.ps1 -Python .\.venv\Scripts\python.exe -Iscc 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'

W dist/ powstaną instalator, portable ZIP i SHA256SUMS.txt. Workflow Build Windows
release buduje te same pliki na żądanie. Instalacja dla bieżącego użytkownika,
ze skrótami i deinstalatorem. Modelu Ollama nie dołączamy do paczki.

## Grupa laboratoryjna — pierwotny spis

- Stanisław - turecki
- MACIEJ - KUTNOWSKI
- Daniel - sochaczewski
- Jan - miński
- Dominik - koniński
- Kacper - legnicki
- Tymoteusz - toruński
- Dawid - bocheński
- Michał - biłgorajski
- Bartek - radomszczański
- Marcin - miński
- Jakub - chełmski
- Julia - hajnowski
- Jan - warszawski

## LAB 4 – indeks przejezdności terenu (IOP)

Skrypty (kontener `python`):

| Krok | Polecenie | Wynik |
|---|---|---|
| normalizacja + wagi + IOP | `python /app/compute_iop.py` | `grid.h3_iop`, widoki `grid.h3_iop_res7/8/9`, `grid.iop_weights`, styl QGIS w `public.layer_styles` |
| mapy PNG | `python /app/plot_iop.py` | `/app/output/iop_res{7,8,9}.png` |

Metoda VRF wg K. Pokonieczny (2018), *Comparison of land passability maps created with use of different spatial data bases*, Geografie 123/3 (wzory 1–2, rys. 4):

1. Normalizacja kryteriów min-max (wzór 1): `k = (V − Vmin) / (Vmax − Vmin)` → 0..1, osobno dla każdej rozdzielczości H3 (jednostki m², m, szt. przestają mieć znaczenie).
2. Współczynniki IVRF (wagi) `∈ [−1, 1]` z `app/iop_weights.csv`: dodatnie ułatwiają przejazd, ujemne utrudniają, 0 = neutralne.
3. `iop_suma = Σ kᵢ·IVRFᵢ` (wzór 2); dodatkowo `iop_srednia = iop_suma / n` (wariant z zajęć, −1..1).
4. `iop_norm` – ponowna normalizacja min-max `iop_suma` do 0..1 (0 = najgorsza, 1 = najlepsza przejezdność w powiecie).

Klasy (`iop_klasa`): 5 równych przedziałów `iop_norm` od 0 do 1, kolory czerwony (0) → biały (0,5) → zielony (1).
W QGIS wystarczy dodać warstwę `grid.h3_iop_res*` – styl wczyta się automatycznie.

Wymaga `grid.h3_aggregation` z kolumną `resolution` (aktualna wersja `aggregate_h3.py`).
Workflow `Start Remote Database` liczy IOP po każdym pushu i publikuje mapy jako artefakt `iop-maps-<środowisko>`.

## GUI (Tkinter, bez dodatkowych pakietów na hoście)

Uruchom z katalogu repozytorium, przy działającym `docker-compose-local.yml`:

```powershell
py gui/lab3_app.py        # panel: kontenery, kontrola bazy, agregacja, Oblicz IOP, Mapy PNG
py gui/h3_map.py          # mapa H3: klasy IOP lub dowolne kryterium *_norm, szczegóły komórki
py gui/weights_editor.py  # edytor wag IVRF -> app/iop_weights.csv, "Zapisz i przelicz IOP"
```

Mapę i edytor wag można też otworzyć przyciskami w panelu. Na mapie: kółko myszy = zoom,
przeciąganie = przesuwanie, kliknięcie heksagonu = IOP komórki i kryteria o największym wpływie (k·w).

## Aplikacja GIS (Tkinter, branch `gui/mapa-gis`)

```powershell
py gui/gis_app.py         # albo przycisk „Aplikacja GIS” w panelu lab3_app.py
```

Tylko biblioteka standardowa Pythona – SHP, układy współrzędnych i PDF są zaimplementowane w `gui/`.
Przy pierwszym uruchomieniu zakładasz konto (zapis w `gui/users.json`, hasła PBKDF2-SHA256, plik w `.gitignore`).
Każdy przycisk paska narzędzi otwiera okno modalne.

| Przycisk | Funkcja |
|---|---|
| Wczytaj SHP | przeglądarka folderów i plików `.shp` (+ systemowe „Przeglądaj…”), rozpoznanie układu z `.prj` (2180, 4326, 3857, dowolny TM), przeliczenie do EPSG:2180 |
| H3 z PostGIS | warstwa `grid.h3_iop` (R7/R8/R9) + granica `public.powiat` (wymaga `docker-compose-local.yml`) |
| Analiza i wagi | suwak wagi IVRF −1..1 przy każdym kryterium `*_norm`, IOP przeliczany na żywo (Σ k·w → min-max, jak `compute_iop.py`), zapis do `app/iop_weights.csv`, przeliczenie w PostGIS |
| Styl warstwy | jeden symbol albo schemat stopniowany: pole, zakres min–max, liczba klas, kolory schematu, obrys |
| Szukaj | wyszukiwanie w atrybutach (pole / wszystkie pola, `zawiera = ≠ > ≥ < ≤`), tabela wyników, zaznaczanie i zoom |
| Zoom do obiektu | lista obiektów warstwy z filtrem, zoom do obiektu / warstwy / wszystkich warstw |
| Pomiar odległości | 2 punkty na mapie → odległość w metrach (geodezyjna GRS80 + płaska 2180) |
| Warstwa punktowa / Zapisz SHP | dodawanie punktów kliknięciem (Ctrl+Z cofa, Esc kończy), zapis `.shp/.shx/.dbf/.cpg/.prj` (EPSG:2180) |
| Jasny / ciemny | motyw całej aplikacji i tła mapy |
| Eksport PDF | wektorowy PDF (A4/A3, poziomo/pionowo) z legendą, podziałką, skalą wydruku i osadzoną czcionką |
| Wyloguj | potwierdzenie i powrót do ekranu logowania |

Panel warstw: widoczność, kolejność rysowania (▲▼, góra listy = na wierzchu), usuwanie, legenda pod każdą warstwą.
Pasek stanu: współrzędne kursora w EPSG:4326 / 3857 / 2180, aktualna skala (można wpisać własną), tryb pracy.
Mapa: kółko = zoom, przeciąganie = przesuwanie, klik = informacje o obiekcie.
