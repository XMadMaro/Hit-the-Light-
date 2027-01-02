# Etap 1b — zamknięta kohorta 10 warsztatów z Bytomia

**Stan:** kohorta **zamknięta** — 10 różnych warsztatów w Bytomiu, 5 z wcześniejszych analiz + 5 nowych. Nie dokładamy firm i nie zmieniamy składu w trakcie badania: mierzymy dokładnie te same rzeczy dla każdego z dziesięciu.

**Cel:** udowodnić jakość diagnozy, zanim zaczniemy rozmowy sprzedażowe (Etap 2). Zero nowego kodu audytora i zero backendu.

**Arkusz roboczy:** `faza-0/kohorta-bytom.csv` (10 wierszy w kolejności 1–10 poniżej, UTF-8 BOM).
**Szablon pusty:** `faza-0/szablon-firmy.csv` — bez zmian.

---

## 1. Lista kohorty (kolejność = numeracja w arkuszu i w dzienniku)

| # | Warsztat | Adres | Strona WWW — status wstępny | Do ręcznego potwierdzenia |
|---|---|---|---|---|
| 01 | ASG Serwis - Warsztat samochodowy - mechanik Bytom | Piekarska 122 | `http://asgserwis.pl` — **POTWIERDZONA** | liczba i ocena opinii ze zrzutu; **kontrola negatywna** (dobrze prowadzona strona) |
| 02 | Auto Serwis Łapka - Warsztat samochodowy Łapka | Witczaka 42 | `http://autoserwislapka.pl` — **POTWIERDZONA** | telefon `791 668 297` i 200 opinii z raportu AI bez zrzutu; strona istnieje (nie „brak strony") |
| 03 | Bosch Car Service ADAR | Celna 35 | `http://adar.bytom.pl` — **POTWIERDZONA** | telefon `32 282 31 421` (z dodatkową cyfrą); sprzeczne godziny 8:00–16:00 vs 8:00–17:00 |
| 04 | ZAWSERWIS - Auto Serwis, Warsztat samochodowy, Wulkanizacja, Klimatyzacja | Świętej Elżbiety 6 | **DO POTWIERDZENIA** (`url = DO UZUPEŁNIENIA`) | wcześniejszy raport AI podawał `zawserwis.pl` — nie traktujemy go jako potwierdzonego; brak godzin na WWW |
| 05 | Warsztat Sikorskiego 9 | Generała Władysława Sikorskiego 9 | `http://sikorskiego9.pl` — **POTWIERDZONA** | nazwa i telefon (ukryty pod przyciskiem); dwa podmioty pod tym adresem |
| 06 | Gorczyński Auto Serwis mechanika i elektromechanika - warsztat samochodowy | Wrocławska 26 | **NIE ZNALEZIONO POTWIERDZONEJ STRONY** (`DO UZUPEŁNIENIA`) | ręcznie potwierdzić brak domeny → dopiero wtedy wpisać `BRAK STRONY` |
| 07 | Autocomplex | Młyńska 4 | **NIE ZNALEZIONO POTWIERDZONEJ STRONY** (`DO UZUPEŁNIENIA`) | ręcznie potwierdzić brak domeny → dopiero wtedy wpisać `BRAK STRONY` |
| 08 | PM-CAR Serwis Samochodowy Marcin Kokot | Graniczna 14 | **TYLKO PROFIL ZEWNĘTRZNY** (`DO UZUPEŁNIENIA`) | profil [ProfiAuto](https://catalog.profiauto.pl/warsztaty-samochodowe/slaskie/bytom/profiauto-serwis-pm-car-marcin-kokot) to katalog, **nie strona własna**; sprawdzić, czy domena istnieje |
| 09 | Chamera Car Service \| Mechanika i Wulkanizacja Bytom | Karbowska 1 | `http://chameracarservice.pl` — **POTWIERDZONA** | liczba i ocena opinii ze zrzutu |
| 10 | Moto-Bartosz. Machura B. | Tulipanów 29 | **NIE ZNALEZIONO POTWIERDZONEJ STRONY** (`DO UZUPEŁNIENIA`) | ręcznie potwierdzić brak domeny → dopiero wtedy wpisać `BRAK STRONY` |

Źródło adresów i profili: katalogi warsztatów, strony firm i profile lokalne.

### Ważne o statusie stron

**Nie oznaczamy żadnej z firm 04, 06, 07, 08, 10 jako definitywnie pozbawionej strony** bez ręcznej kontroli. W arkuszu mają one `url = DO UZUPEŁNIENIA`, więc skrypt pomija je **bez żądań sieciowych**. Po potwierdzeniu braku własnej domeny zamień `DO UZUPEŁNIENIA` na `BRAK STRONY` — wtedy uruchomi się pełnoprawna ścieżka Local Presence, nie „0 punktów". Profilu ProfiAuto (firma 08) **nie wolno** wpisać do kolumny `url` jako strony własnej; pozostaje w kolumnie `profil_zewnetrzny`.

### Oceny i liczby opinii

Wszystkie kolumny `opinie_liczba`, `opinie_ocena` i `konkurent*_opinie`, `konkurent*_ocena` są **puste**. Oceny z wklejonej mapy (4,7 / 4,4 / 4,8 / 4,9 / 4,7 / 4,6 / 4,1 / 4,9 / 5,0 / 4,7) **nie mają daty ani liczby opinii**, więc nie są dowodem i nie trafiają do raportu dla właściciela. Dopiero zrzut wizytówki Google z datą otwiera kartę 1.

Blokada jest egzekwowana w kodzie (`zbierz-dowody.py` v0.2): dopóki nie ma liczby, oceny i źródła ze słowem „zrzut", `dowody.json` ma `opinie.status_weryfikacji = DO_WERYFIKACJI_RECZNIE`, karta 1 w `raport-1-ekran.html` pokazuje ostrzeżenie zamiast liczb, a `skrypt-wideo-90s.md` zaczyna się od **„NIE NAGRYWAJ"**.

Telefony ADAR i Łapki również nie są wpisane do arkusza: pochodzą z niezweryfikowanych raportów AI, a skrypt traktuje kolumnę `telefon` jako deklarację właściciela. Wpisz je dopiero po potwierdzeniu, inaczej porównanie `telefon_w_tekście` wygeneruje fałszywy alarm.

---

## 2. Zasady stałe dla całej dziesiątki

1. 10 różnych warsztatów samochodowych w Bytomiu — **skład zamknięty**.
2. Nazwy i adresy zgodne z listą powyżej; numeracja `01…10` stabilna w arkuszu, pakietach i dzienniku.
3. Status strony WWW potwierdzony **ręcznie** (`status_strony`); do potwierdzenia nie traktujemy jako `BRAK STRONY`.
4. Liczba opinii i ocena **wyłącznie ze zrzutu Google Maps z datą** (`opinie_zrodlo`), bez scrapingu.
5. Zrzut ekranu **390 × 844** dla każdej firmy (`screenshot.png`); dla ścieżki bez strony — zrzut wizytówki.
6. Wynik audytu skryptem + porównanie raw HTML vs DOM po renderze JS.
7. **Próba celowa, nie reprezentatywna:** w składzie są zarówno firmy z problemami, jak i dobrze prowadzone (np. ASG Serwis jako kontrola negatywna przeciw fałszywym alarmom). Celowe typowanie kandydatów bez strony oznacza nadpróbkowanie ścieżki Local Presence — przy opisie wyniku zawsze piszemy „próba celowa, 10 warsztatów w Bytomiu", a bramka `≥3/10` dowodzi gotowości do zapłaty **w tej próbie**, nie stanu całego rynku.

Dwa dodatkowe kolumny w arkuszu względem `szablon-firmy.csv` (`status_strony`, `profil_zewnetrzny`) są opcjonalne i ignorowane przez skrypt; konkurentów (3 na firmę) ustawiono deterministycznie z tej samej zamkniętej kohorty, z pustymi liczbami opinii do uzupełnienia ze zrzutów.

---

## 3. Jedna komenda startowa

Przed pierwszym użyciem zewnętrznym podmień `DOMENA_PL = "twojadomena.pl"` w `faza-0/zbierz-dowody.py` na rzeczywistą domenę kontaktową w `User-Agent`.

```bash
python3 faza-0/zbierz-dowody.py --selftest
python3 faza-0/zbierz-dowody.py --csv faza-0/kohorta-bytom.csv
```

Pierwsze uruchomienie wygeneruje pakiety dla **5 firm z potwierdzonym URL** (01, 02, 03, 05, 09); pozostałe 5 wierszy zostanie pominiętych aż do ręcznego potwierdzenia statusu strony.

---

## 4. Kolejność wykonania (bez nowego kodu)

| Krok | Zadanie | Warunek zakończenia |
|---|---|---|
| 1 | Ręcznie potwierdzić status strony dla 04, 06, 07, 08, 10 | 10/10 statusów wpisanych w `status_strony`; `BRAK STRONY` tylko tam, gdzie brak domeny jest pewny |
| 2 | Weryfikacja opinii Google | 10/10: zrzut + liczba + ocena + data w `opinie_zrodlo` |
| 3 | Zrzuty mobilne 390×844 | 10 udokumentowanych przypadków w `faza-0/pakiety/NN-nazwa/` |
| 4 | Uruchomienie skryptu | wyniki i dowody dla wszystkich dostępnych stron (`OK` / `BLOCKED_BY_ROBOTS` / `BLOCKED_BY_WAF`), 0 `SITE_ERROR` z naszej winy |
| 5 | Kontrola raportów | brak nieuzasadnionych twierdzeń, 0 niezweryfikowanych liczb, `UNKNOWN ≠ FAIL` |
| 6 | Rozmowy z właścicielami | w `dziennik-10-firm.csv`: reakcja 1–5 na 3 karty, **które pytanie biznesowe** wywołało reakcję (czy klient może zadzwonić / przyjechać / zrozumieć ofertę / trafić pod adres / ocenić cenę), zadeklarowana cena, decyzja `TAK / NIE / BEZ DECYZJI` |
| 7 | Bramka Fazy 1 | **≥3/10** płatnych audytów + wiadomo, które dowody zadziałały |

Krok 4 można wykonać częściowo już teraz na 5 potwierdzonych URL-ach, żeby wychwycić `robots.txt`/WAF przed uzupełnieniem reszty.

**Zasady bez zmian:** v0.1 bez AI w ocenie i bez punktacji w Fazie 0, 0 linii kodu audytora przed bramką, żadnych obietnic pozycji/cytowania/sprzedaży, dane JDG i zrzuty zgodnie z RODO, 90 dni retencji surowych pakietów.
