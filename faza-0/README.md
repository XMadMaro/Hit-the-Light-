# Faza 0 — test lejka na 10 lokalnych firmach

**Zasada naczelna: zero kodu audytora, zero bazy danych, zero panelu.** Celem jest odpowiedź na jedno pytanie: *czy właściciele lokalnych firm reagują na nasze trzy dowody i czy są gotowi zapłacić za audyt?* Jeśli nie — zmieniamy ofertę, nie budujemy backendu.

Czas: 1–2 tygodnie · Nakład: 10 firm z jednej branży i miasta · Brama wyjściowa: **≥3/10 właścicieli deklaruje płatny audyt** i wiadomo, które 3 dowody zadziałały.

---

## Co jest w pakiecie

| Plik | Zastosowanie |
|---|---|
| `szablon-firmy.csv` | Pusty szablon arkusza: 10 firm, ręczne dane o opiniach i 3 konkurentach |
| `kohorta-bytom.csv` | **Zamknięta kohorta Etapu 1b**: 10 warsztatów z Bytomia (5 z wcześniejszych analiz + 5 nowych), wstępny status strony WWW, wszystkie liczby opinii puste do czasu zrzutu z datą (patrz `ETAP-1b.md`) |
| `zbierz-dowody.py` | Pomocnik CLI (Python 3.10+, wyłącznie stdlib): pobiera stronę główną, robi 10 stałych + 1 warunkowe twarde sprawdzenie surowego HTML i generuje pakiet dowodowy |
| `dziennik-10-firm.csv` | Arkusz zapisu reakcji, zatrzymań rozmowy, ceny i decyzji |
| `karta-rozmowy-15min.md` | Scenariusz rozmowy + zasady prawne i etyczne |
| `pakiety/NN-nazwa/` | Wygenerowane dla każdej firmy: `dowody.json`, `raport-1-ekran.html`, `skrypt-wideo-90s.md` + miejsce na `screenshot.png` |

---

## Krok po kroku

### 1. Wybierz 10 firm z jednej branży i miasta

Kryteria: firma lokalna, usługowa, z telefonem w ofercie; w tym **co najmniej 2 firmy bez własnej strony** — pełnoprawna ścieżka Local Presence, nie „0 punktów". Uwaga: **Auto Serwis Łapka ma stronę** (`autoserwislapka.pl`), więc przypadek „brak strony" muszą obsadzić inne firmy z kohorty. Zapisz sposób wyboru (np. „pierwsze 10 wyników dla zapytania X w Google Maps, data Y") — to samo źródło posłuży potem w benchmarku.

**Dla tej rundy skład jest zamknięty:** [`kohorta-bytom.csv`](kohorta-bytom.csv) — 10 warsztatów samochodowych z Bytomia, próba celowa (nie ranking „najlepszych mechaników", nie próba reprezentatywna). Nie dokładamy ani nie zmieniamy firm w trakcie badania. Szczegóły i kolejność kroków: [`ETAP-1b.md`](ETAP-1b.md).

### 2. Wypełnij arkusz firm

Dla zamkniętej kohorty bytomskiej wypełniasz `kohorta-bytom.csv`; `szablon-firmy.csv` służy do kolejnej kohorty.

- **Usuń dwa wiersze `PRZYKŁAD — USUŃ`** przed uruchomieniem szablonu.
- Opinie i oceny wpisuj **ręcznie ze zrzutu wizytówki Google**, zawsze z datą i źródłem w kolumnie `opinie_zrodlo` (np. `zrzut Google Maps, 2027-01-05`). Nie automatyzujemy pobierania opinii, nie scrapujemy Google.
- Konkurentów wpisuj ręcznie (3 firmy z tej samej branży i miasta) razem z liczbą opinii i oceną.
- Brak strony wpisz jako `BRAK STRONY` w kolumnie `url` — nie zostawiaj pustej komórki.

### 3. Uruchom pomocnik

```bash
python3 faza-0/zbierz-dowody.py --csv faza-0/kohorta-bytom.csv
```

Dla jednej firmy interaktywnie:

```bash
python3 faza-0/zbierz-dowody.py --interactive
```

Test czystych funkcji (bez sieci):

```bash
python3 faza-0/zbierz-dowody.py --selftest
```

Skrypt **nie liczy punktów** w Fazie 0 — testujemy dowody, nie algorytm. Dla każdej firmy powstaje katalog `faza-0/pakiety/NN-nazwa/` z trzema plikami.

**Zasady bezpieczeństwa i uczciwości pomocnika:**
- pobiera wyłącznie wskazaną stronę główną (nie crawluje podstron),limit 1 MiB i 10 s, max 3 przekierowania;
- sprawdza roboty `robots.txt` dla własnego User-Agent i **nie pobiera strony, gdy są zablokowane** (`BLOCKED_BY_ROBOTS`);
- blokuje adresy niepubliczne (prywatne, loopback, link-local, multicast, metadane chmurowe) przed każdym żądaniem i przekierowaniem;
- przy HTTP 401/403/429/503 zapisuje `BLOCKED_BY_WAF` i **nie próbuje obejść blokady**;
- przed pierwszym użyciem zewnętrznym podmień `DOMENA_PL` / adres kontaktowy w `UA` w pliku `zbierz-dowody.py` na swoją rzeczywistą domenę.

### 4. Uzupełnij zrzut telefonu 390×844 (krok ręczny)

Dla każdej firmy z działającą stroną:
1. Otwórz stronę w Chrome → `F12` → ikona urządzenia → ustaw **390 × 844**, DPR 2 lub 3.
2. Zrób zrzut pierwszego ekranu (nie „full page" — interesuje nas pierwszy ekran klienta).
3. Zapisz jako `screenshot.png` w katalogu `faza-0/pakiety/NN-nazwa/`.
4. W DevTools → Elements / Sources sprawdź ręcznie, czy telefon, cennik i opis usługi istnieją **bez JavaScriptu** (widok „Disable JavaScript" lub porównanie z `dowody.json`). Zapisz wynik w dzienniku w kolumnie `raw vs DOM`.

Plik `raport-1-ekran.html` automatycznie wstawi zrzut, gdy tylko pojawi się `screenshot.png`. Dla firmy bez strony zrób zrzut wizytówki Google i zapisz go jako `screenshot.png` — karta 2 nadal pokazuje dowód.

### 5. Przeprowadź 15-minutową rozmowę i nagraj 90-sekundowe wideo

Scenariusz i zasady prawne: `karta-rozmowy-15min.md`. Gotowy tekst lektorski z faktami danej firmy znajdziesz w `skrypt-wideo-90s.md`. Otwierasz `raport-1-ekran.html` w przeglądarce na jednym ekranie i przewijasz powoli — **bez klikania po zakładkach podczas nagrania**.

### 6. Wypełnij `dziennik-10-firm.csv` po każdej rozmowie

Najważniejsze kolumny: ocena reakcji na każdą z trzech kart (1–5), moment w którym rozmowa się zatrzymała, zadeklarowana cena, decyzja `TAK / NIE / BEZ DECYZJI`. Nie wnioskuj z deklaracji „może później" — licz tylko konkretne „tak, za ile i kiedy".

---

## Wnioski z pierwszych 5 audytów (Bytom, warsztaty)

Wklejone rozmowy z modelem AI o 5 bytomskich warsztatach (ADAR, ASG Serwis, ZAWSERWIS, Sikorskiego 9, Auto Serwis Łapka) zostały przeanalizowane w [`docs/wnioski-raporty-bytom-2027-01-01.md`](../docs/wnioski-raporty-bytom-2027-01-01.md). Najważniejsze skutki dla pakietu: dodano sprawdzenia `godziny_w_tekście` i `szum_menu` oraz kolumnę „czy padło pytanie o cenę / technologię" w dzienniku. **Korekta danych testowych:** Auto Serwis Łapka *ma* stronę `autoserwislapka.pl` — nie jest przypadkiem „brak strony"; przykłady w `szablon-firmy.csv` są oznaczone jako `PRZYKŁAD` i nie są danymi produkcyjnymi.

## Brama wyjściowa do Fazy 1

| Warunek | Co robimy dalej |
|---|---|
| **≥3/10** płatnych audytów + wiadomo, które 3 dowody wywołały reakcję | Kodujemy Fazy 1: ~12 reguł z dowodów, które faktycznie sprzedały, evidence bundle, `rules_version`, coverage gate, HTML+PDF |
| 1–2/10 albo reakcja na inne dowody niż zakładane | **Zmieniamy ofertę i karty dowodowe**, nie piszemy audytora |
| 0/10 | Zatrzymujemy projekt lub zmieniamy segment/branżę, zanim wydamy choćby jeden dzień na kod |

Dodatkowo z dziennika bierzemy: rzeczywisty próg ceny, najczęstsze obiekcje, listę dowodów o najwyższym wpływie oraz to, czy wersja „brak strony" sprzedaje się lepiej niż audyt istniejącej witryny. Te dane stają się wagami pierwszej `rules_version` — zamiast hipotezy z dokumentu.

---

## Czego w Fazie 0 NIE robić

- Nie budować panelu CRUD, logowania, bazy danych ani kolejki zadań.
- Nie używać LLM do oceny strony ani nie tworzyć „AI visibility score".
- Nie pobierać automatycznie opinii z Google ani nie obchodzić blokad WAF/robots.txt.
- Nie wysyłać masowych SMS-ów ani maili do dawnych baz bez udokumentowanej zgody; nie prosić o opinię tylko zadowolonych klientów, nie dawać nagród za opinię, nie sugerować treści opinii.
- Nie obiecywać pozycji w Google, cytowania przez AI ani wzrostu sprzedaży.
