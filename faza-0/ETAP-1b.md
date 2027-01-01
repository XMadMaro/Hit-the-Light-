# Etap 1b — pakiet startowy kohorty bytomskiej

**Cel:** udowodnić jakość diagnozy, zanim zaczniemy rozmowy sprzedażowe (Etap 2). Zero nowej technologii, zero kodowania audytora.

**Arkusz roboczy:** `faza-0/kohorta-bytom.csv` (10 wierszy, UTF-8 BOM, 21 kolumn zgodnych z `szablon-firmy.csv`).
**Szablon pusty:** `faza-0/szablon-firmy.csv` — bez zmian, do nowej kohorty.

---

## Co jest w arkuszu, a co wymaga weryfikacji

| Wiersz | Firma | Strona | Dane pewne z materiału | **Do weryfikacji ręcznej** |
|---|---|---|---|---|
| 01 | ADAR | `https://adar.bytom.pl` | ul. Celna 35, Bytom; sprzeczne godziny 8:00–16:00 vs 8:00–17:00; robocze menu | telefon `32 282 31 421` (z dodatkową cyfrą); liczba i ocena opinii |
| 02 | ASG Serwis | `https://asgserwis.pl` | ul. Piekarska 122, Bytom; spójny NAP na WWW, brak cennika | **„400 opinii" vs „64 opinie"** w DobryMechanik — nie wpisywać żadnej z tych liczb bez zrzutu |
| 03 | ZAWSERWIS | `https://zawserwis.pl` | ul. Świętej Elżbiety 6, Bytom; brak godzin na WWW | „170 opinii" z raportu AI (bez źródła i daty); telefon |
| 04 | Warsztat przy Sikorskiego 9 | `https://sikorskiego9.pl` | ul. Sikorskiego 9, Bytom; telefon nie w tekście, tylko pod przyciskiem; dwa podmioty pod adresem | **nazwa firmy i numer telefonu do potwierdzenia**; liczba opinii |
| 05 | Auto Serwis Łapka | `https://autoserwislapka.pl` | ul. Witczaka 42, Bytom; strona istnieje (nie jest przypadkiem „brak strony"), 24 usługi z duplikatami, brak godzin i cennika | telefon `791 668 297` i „200 opinii" z raportu AI bez zrzutu |
| 06–10 | `DO UZUPEŁNIENIA 06` … `10` | `DO UZUPEŁNIENIA` | zarezerwowane numery porządkowe kohorty | **wybrać 5 kolejnych warsztatów z Bytomia**; w tym co najmniej 2 bez własnej strony (`BRAK STRONY` w kolumnie `url`), aby przetestować pełnoprawną ścieżkę Local Presence |

Wszystkie pola `opinie_liczba`, `opinie_ocena` oraz `konkurent*_opinie`, `konkurent*_ocena` są **celowo puste**. Raporty Gemini/Perplexity nie są bazą danych: zawierają sprzeczne liczby i konfabulacje (`docs/wnioski-raporty-bytom-2027-01-01.md` §2). W kolumnie `opinie_zrodlo` każdy wiersz ma jawną blokadę `DO WERYFIKACJI RĘCZNEJ`.

Blokada jest egzekwowana w kodzie: dopóki `opinie_liczba`, `opinie_ocena` i `opinie_zrodlo` (ze słowem „zrzut") nie są uzupełnione, `dowody.json` ma `opinie.status_weryfikacji = DO_WERYFIKACJI_RECZNIE`, karta 1 w `raport-1-ekran.html` pokazuje ostrzeżenie zamiast liczb, a `skrypt-wideo-90s.md` zaczyna się od **„NIE NAGRYWAJ"**. Żadnego takiego pakietu nie wolno pokazać właścicielowi.

---

## Jedna komenda startowa

Przed pierwszym użyciem zewnętrznym podmień `DOMENA_PL = "twojadomena.pl"` w `faza-0/zbierz-dowody.py` na rzeczywistą domenę kontaktową w `User-Agent`.

```bash
python3 faza-0/zbierz-dowody.py --selftest
python3 faza-0/zbierz-dowody.py --csv faza-0/kohorta-bytom.csv
```

Wiersze `DO UZUPEŁNIENIA` są pomijane bez żądań sieciowych, a numeracja `01…10` pozostaje stabilna.

---

## Checklista przed Etapem 2 (rozmowy)

1. **Zapisz metodę wyboru 10 firm** (np. „pierwsze 10 wyników dla zapytania X w Google Maps, data Y") — na razie 5 to kohorta z rozmów AI, nie rama benchmarku.
2. **Zweryfikuj ręcznie opinie** ze zrzutu wizytówki Google: wpisz liczbę, ocenę i `zrzut Google Maps, YYYY-MM-DD` do arkuszu. Bez scrapingu Google.
3. **Zweryfikuj telefon ADAR i Łapki** — skrypt zwraca `WARN` dla `32 282 31 421` (niepoprawny numer PL; poprawka z poprzedniego PR chroni przed cichym `+32…`).
4. **Zrzut 390×844** dla każdej firmy (`screenshot.png` w `faza-0/pakiety/NN-nazwa/`); dla wiersza bez strony — zrzut wizytówki Google.
5. **Raw vs DOM** w DevTools: czy telefon, cennik i opis usługi istnieją bez JS; wpisz do `dziennik-10-firm.csv`.
6. **Porównaj kolejność 3 kart** z priorytetami z raportów AI (czy nasze dowody pokazują to samo, tylko z adresem i hashem).
7. Dopiero po tym: 10 rozmów z ofertą płatnego audytu i bramka **≥3/10** (`faza-0/karta-rozmowy-15min.md`).

**Zasady bez zmian:** v0.1 bez AI w ocenie, `UNKNOWN ≠ FAIL`, 0 linii kodu audytora przed bramką, żadnych obietnic pozycji/cytowania/sprzedaży, dane JDG i zrzuty zgodnie z RODO.
