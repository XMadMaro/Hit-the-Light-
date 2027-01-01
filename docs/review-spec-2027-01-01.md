# Weryfikacja specyfikacji: Audytor stron biznesowych i agentowych

**Data:** 2027-01-01 · **Zakres:** tekst v0.1 + poprawki v0.2, v0.3, v0.4 (wklejone w jednej wiadomości)
**Status:** review niezależne, przed jakimkolwiek kodem

> **Pochodzenie recenzji i tryb weryfikacji:** jedynym materiałem źródłowym był tekst wklejony bezpośrednio do tej rozmowy 2027-01-01. Recenzent nie miał dostępu do żadnego pliku kanonicznego ani „pełnego oryginału" (w repozytorium istnieje wyłącznie `README.md`). Wszystkie zarzuty strukturalne z §3.1 zostały zweryfikowane dosłownie na wklejonym tekście i są w §3.0 zacytowane. Jeśli istnieje inny, kanoniczny plik specyfikacji, **§3.1 należy ponownie zweryfikować na tym pliku i usunąć zarzuty, które mu nie odpowiadają** — przed konsolidacją do `SPEC.md v1.0`.

---

## 1. Werdykt

**Pomysł jest dobry, a moment na jego realizację — jeszcze lepszy.** To jedna z nielicznych kategorii narzędzi SEO/AI, które nie obiecują „pozycji w Google" ani „cytowania przez AI", tylko mierzalne, powtarzalne warunki kontaktu: czy firma jest znaleziona, zrozumiana, wiarygodna i czy da się do niej zadzwonić. Połączenie dowodu technicznego z lejkiem sprzedażowym (opinie → audyt → strona → opieka) jest spójne biznesowo, a rozdzielenie audytu technicznego od pomiaru odpowiedzi modeli (v0.2) chroni przed największą pułapką tego rynku: niestabilnością „AI visibility score".

**Specyfikacja wymaga jednak istotnych poprawek zanim trafi do implementacji.** Nie przez zły pomysł, lecz przez to, że wklejony tekst to *kronika czterech kolejnych audytów*, a nie jeden obowiązujący dokument: zawiera sprzeczne modele punktacji, zduplikowane i przestawione numery (§3.0), niesprecyzowane minimum dowodów oraz konflikt między obietnicą raportu o opiniach Google a brakiem dopuszczalnego źródła tych danych. Najważniejszy błąd architektoniczny do naprawy: **obecna definicja „powtarzalności" i „Evidence Coverage" pozwala stronie zablokowanej przez WAF otrzymać wyższy wynik niż stronie w pełni zaudytowanej.**

Rekomendacja w jednym zdaniu: **modułowy monolit (domyślnie TypeScript, ale wybór języka należy do zespołu utrzymującego), z osobnym workerem przeglądarki, Postgresem na metadane/wyniki, magazynem obiektowym na niezmienne pakiety dowodów, regułami punktacji jako wersjonowanymi danymi oraz CLI + wąskim API zamiast panelu CRUD — a przed pierwszą linią kodu test lejka na 10 firmach z Fazy 0.**

---

## 2. Co w specyfikacji jest bardzo dobrze

| Element | Dlaczego to mocna decyzja |
|---|---|
| Determinizm v0.1 i brak AI w ocenie | Raport z dowodem da się obronić przed właścicielem i porównać po 30 dniach; unika się „czarnej skrzynki", która w tym segmencie dyskredytuje narzędzia. |
| Jawne rozdzielenie robotów wyszukiwania / fetch na żądanie / trening (3.2, v0.4 M) | Blokada `GPTBot` nie musi oznaczać blokady cytowania — to realna, często pomijana różnica; `Google-Extended` poprawnie potraktowany jako token kontroli, nie robot indeksujący. |
| Zamiast „co do znaku" → normalizacja E.164, adresu, godzin (v0.2 C) | Eliminuje najczęstsze fałszywe alarmy w audytach NAP. |
| Raw HTML vs rendered DOM (v0.2 DIV, v0.4 T) | Wysoka wartość diagnostyczna: część fetcherów nie wykonuje JS, więc telefon/cena niewidoczne w SSR to realny brak, nie drobiazg. |
| Progi zamiast surowego Lighthouse, INP tylko z RUM, TBT nazwany po imieniu (v0.2 D, v0.4 U) | Poprawna metodologia pomiarowa; unika pseudo-determinizmu. |
| Statusy `PASS/WARN/FAIL/UNKNOWN/NOT_APPLICABLE` + grouping przyczyn (v0.4 O) | Jedna usterka (np. konfiguracja HTTPS) nie powinna być karana pięć razy. |
| `rules_version`, hash treści, środowisko, wersja parsera (v0.2 DIX, v0.4 N) | Warunek porównywalności „przed i po 30 dniach" oraz uczciwej kalibracji wag. |
| Test lejka na 10 firmach **przed** budową backendu (v0.3 pkt 9) | Najlepsza decyzja w całym dokumencie; odwraca typowy błąd „zbudujmy najpierw produkt". |
| Ograniczenia prawne i etyczne w PL (v0.3 pkt 5, v0.4 R–V), trzy warstwy pomiaru efektu | Chroni Marka przed realnym ryzykiem (RODO, UOKiK, warunki Google) i przed nadinterpretacją „klik = klient". |

---

## 3. Najważniejszy problem: dokument nie jest specyfikacją, tylko warstwą poprawek

### 3.0 Weryfikacja zarzutów strukturalnych na tekście wklejonym w rozmowie

Ponieważ pojawiła się wątpliwość, czy §3.1 opisuje faktycznie wklejoną wersję, poniżej dosłowne fragmenty z wiadomości źródłowej (2027-01-01). Każdy zarzut jest sprawdzalny bez odwołania do pamięci:

| Zarzut z §3.1 | Dosłowny fragment tekstu wklejonego w rozmowie | Wynik |
|---|---|---|
| Dziury i przestawiona numeracja 1–11, w tym „15. Ryzyka" | `2. Użytkownicy i zastosowania` → `3. Marek przed kontaktem…` → `5. Klient po wdrożeniu…` (brak `4`) → `8. Zakres v0.1…` → `3.1…3.6` → `4. Karta punktowa` → `5. Raport` → `6. Jedna strona…`, `7. Załącznik…`, `8. Porównanie…`, `9. Eksport…` → `10. Zakres v0.2…` → `7. Zakres v0.3…` → `8. Architektura proponowana` → `9. Kryteria odbioru v0.1` → `10. Audyt trzech stron…` … `14. Żaden punkt raportu…` → `15. Ryzyka i granice` → `11. Następny krok po Nowym Roku` | **Potwierdzone** |
| v0.2: podwójne `C` i `D` + `DI–DIX` | `A. Dwie klasy sprawdzeń`, `B. Automatyczne, twarde proxy`, `C. Ręczna lista kontrolna`, `D. Wydajność w koszykach`, **`C. Zgodność faktów po normalizacji`**, **`D. Dwa wyniki zamiast jednego mieszanego`**, `DI.`, `DII.`, `DIII.`, `DIV.`, `DV.`, `DVI.`, `DVII.`, `DVIII.`, `DIX.` | **Potwierdzone** |
| v0.3 zaczyna się od `G` | `G. Kolejność sprzedaży` | **Potwierdzone** |
| v0.4: powtórzone litery, konflikt `R = sitemap` vs `R = prawo` | `J.`, `K.`, `L.`, `M.`, `N.`, **`L. Bezpieczeństwo crawlera`**, **`M. Rejestr robotów…`**, **`N. Dwa moduły…`**, `O.`, `P.`, `Q.`, `R. Sitemap…`, `S. llms.txt…`, `T. Raw HTML kontra rendered DOM…`, `U. Lighthouse w ustalonych warunkach…`, `V. Dostępność…`, `W. Dane, pipeline…`, **`R. Prawo i pomiar efektu`**, **`S. Moduł opinii…`**, **`T. Wiadomość po usłudze…`**, **`U. Porównania konkurencji…`**, **`V. Pomiar efektu w trzech warstwach…`** | **Potwierdzone** |
| Odsyłacze „v0.4 T" (raw/DOM) i „v0.4 U" (Lighthouse) | `T. Raw HTML kontra rendered DOM na poziomie faktów…`, `U. Lighthouse w ustalonych warunkach…` | **Potwierdzone** |

**Wniosek o kanoniczność:** zarzuty z §3.1 nie zostały skonfabulowane — są wiernym odczytem tekstu wklejonego w tej rozmowie. Jednocześnie sam tekst v0.4 mówi: *„Wklejona wersja urwała się na tabeli ryzyk w punkcie 9, więc wnioski dotyczą punktów 1–8"*, co sugeruje istnienie dłuższego oryginału. Jeśli kanoniczny plik Marka ma czystą numerację (np. v0.2 `A–F`, v0.4 `J–R` bez powtórzeń, ciągłe `1–11`), to **recenzja i kanoniczny plik opisują dwa różne dokumenty** i §3.1 trzeba w całości przerobić na tym pliku, zanim powstanie `SPEC.md v1.0`. Nie można też na podstawie tej rozmowy rozstrzygnąć, który z nich jest kanoniczny — do czasu wskazania pliku §3.1 obowiązuje wyłącznie dla wklejonego tekstu.

### 3.1 Struktura jest niespójna (w wklejonym tekście)

- Numeracja sekcji 1–11 jest przestawiona i ma dziury: „2. Użytkownicy" → pozycje 3, 5, 6, 7 (brak 4), potem „8. Zakres v0.1", dalej „3.1–3.6", „4", „5", „6", „7", „8", „9", „10. Zakres v0.2", „7. Zakres v0.3", „9. Kryteria odbioru", „15. Ryzyka", „11. Następny krok".
- Litery poprawek powtarzają się: w v0.2 dwa razy `C` i dwa razy `D` (oraz `DII`, `DIII`, `DIV`, `DVIII`, `DIX`); v0.3 zaczyna się od `G`; w v0.4 litery `P–W` następnie znów wracają do `R–V` (konflikt: `R` = sitemap vs `R` = prawo, `S` = llms.txt vs `S` = wiadomość po usłudze, `T` = raw/DOM vs `T` = porównania konkurencji, `U` = Lighthouse vs `U` = pomiar efektu, `V` = dostępność vs `V` = trzy warstwy).
- Sam tekst zaznacza: *„Wklejona wersja urwała się na tabeli ryzyk w punkcie 9"* — więc nawet poprawki v0.4 są niepełne.
- Dokument odwołuje się do `standard-strony-biznesowej-agentowej-2027-01-01.md`, **którego nie ma w repozytorium**. W konsekwencji „pięć bramek standardu" nie zostało nigdzie wymienionych, a karta punktowa ma **sześć** kategorii (15+20+20+20+10+15 = 100). Relacja 5 bramek ↔ 6 kategorii nie istnieje, choć v0.4 J/N mówi, że „ma być jawnie zmapowana".

**Poprawka (blocker):** zebrać wszystko w jeden dokument `SPEC.md` v1.0 z tabelą „co zastępuje co" (np. `v0.1 §4 → v0.4 J–M`), jedną numeracją, dołączonym standardem albo jego streszczeniem i jawną mapą bramek → kategorii → reguł. Bez tego żaden programista ani Marek nie wie, który zapis obowiązuje.

### 3.2 Sprzeczności merytoryczne

| # | Konflikt | Dlaczego to ważne | Poprawka |
|---|---|---|---|
| S1 | v0.1: jeden wynik 0–100 i 6 kategorii (w tym „Diagnoza 15" i „Pomiar, retencja, opieka 15" jako lista człowieka) vs v0.2 A–C (kod nie ocenia listy ręcznej) vs v0.4 J–M (PWS, BRS, Coverage) | W PWS 30 z 100 punktów byłoby `UNKNOWN`; nie wiadomo, co sumuje się do 100 | Zdefiniować **osobne, domknięte do 100 zestawy wag** dla PWS i BRS; kategorie ręczne wychodzą z PWS i wchodzą do BRS. „Pięć bramek" zmapować do obu zestawów. |
| S2 | v0.4 M: „UNKNOWN nie jest FAIL i nie obniża wyniku; wynik liczony na zweryfikowanych regułach" | **Błąd krytyczny.** Strona z WAF 403 (np. 10% pokrycia, 1 sprawdzenie `PASS`) dostaje 100/100 i wyprzedza rzetelnie zaudytowaną stronę z 85/100 w rankingu i benchmarku | Wynik liczony na zweryfikowanych wagach **tylko powyżej progu minimalnego pokrycia** (np. ≥60% wag aplikowalnych). Poniżej: status `INSUFFICIENT_EVIDENCE`, wynik niepublikowany, wykluczony z benchmarku. Zawsze pokazywać `score + coverage% + mianownik wag`. `NOT_APPLICABLE` wyłączać z licznika i mianownika, żeby nie dało się „grać" pokryciem. |
| S3 | v0.1 kryterium 11: „dwa audyty tej samej niezmienionej strony dają ten sam wynik punktowy" vs v0.4 N (uczciwy determinizm tylko na zapisanych dowodach; 3 klasy pomiaru) | Kryterium odbioru z v0.1 jest niespełnialne przez Lighthouse/DOM/sieć i skłoni do oszukiwania testów | Zastąpić dwoma testami: (a) **replay**: ten sam `EvidenceBundle` + `rules_version` → identyczny wynik bajt w bajt; (b) **stabilność przy tym samym hashu treści**: identyczny hash treści → identyczne statusy reguł deterministycznych, inny hash (CDN, A/B test, zmiana treści) = **nowy audyt, nie niedeterminizm**; dla reguł zmiennych tolerancja np. ±2 pkt lub zagregowana mediana z jawnym raportem wariancji. |
| S4 | v0.3 G1/G3: raport zaczyna się od „liczby opinii i oceny firmy na tle 3 konkurentów" vs v0.1 §3.3 („wizytówka Google i katalogi wpisywane ręcznie") i v0.4 R–V (brak automatyzacji poza dozwolonymi interfejsami) | Obietnica danych o opiniach konkurentów bez określonego, legalnego źródła; Google Business Profile / Maps nie są dowolnie scrapowalne | Przed kodowaniem wybrać jedną ścieżkę: (i) ręczny wpis przez Marka, (ii) autoryzowane API z zgodą właściciela, (iii) licencjonowany dostawca danych. W v0.1 → wyłącznie (i), z jawnym oznaczeniem źródła i daty. |
| S5 | v0.3 pkt 9 („test lejka przed budową backendu") vs v0.4 W („modułowy monolit z osobnymi workerami… PostgreSQL, magazyn obiektowy") | Ryzyko zbudowania infrastruktury zanim wiadomo, co sprzedaje się właścicielom | Faza 0: arkusz/skrypt + pliki JSON/HTML, zero bazy i kolejki. Dopiero po 10 rozmowach Faza 1 (CLI + SQLite/Postgres). Kolejka i worker → Faza 2. |
| S6 | „Wynik to raport z dowodami, nie opinia" / „audytor nie zgaduje" vs kategorie wymagające człowieka i deklaracji właściciela | Nadmierna obietnica; część karty punktowej jest oceną lub deklaracją | Wprowadzić **proweniencję dowodu** w każdym wyniku: `HTTP_CAPTURE`, `RENDERED_DOM`, `LIGHTHOUSE_RUN`, `MANUAL_CHECKLIST`, `OWNER_DECLARATION`, `THIRD_PARTY_MANUAL`. Raport nazywa je po imieniu. |
| S7 | „Wynik poniżej 80 oznacza listę prac przed publikacją lub przed sprzedażą obietnicy" | Próg 80 jest hipotezą bez kalibracji; automatyczny „gate" może zablokować sprzedaż dobrego zlecenia | Oznaczyć jako `próg roboczy do kalibracji`, nie twardą regułę biznesową; po 10–20 audytach zweryfikować korelację z kontaktami. |
| S8 | „każde sprawdzenie zwraca: status, punkty, dowód, zalecenie jednym zdaniem" vs statusy `UNKNOWN / NOT_APPLICABLE` | Dla `UNKNOWN` nie ma dowodu ani zalecenia merytorycznego | Dla `UNKNOWN`: zalecenie = „brak dowodu — sprawdź ręcznie / odblokuj pobranie"; dla `NOT_APPLICABLE`: bez zaleceń i bez punktów. |

### 3.3 Braki, które trzeba dopisać

1. **Polityka nie-obchodzenia zabezpieczeń** musi obejmować nie tylko platformy AI (v0.2), ale też audytowane strony: bez podszywania się pod innego UA po 403, bez rotacji proxy, bez omijania WAF. `BLOCKED_BY_WAF` jest wynikiem, nie wyzwaniem do obejścia.
2. **RODO po stronie audytora:** surowe HTML i zrzuty 390×844 mogą zawierać dane osób niebędących właścicielem (opinie z imieniem, zdjęcia, dane z formularzy), a dane wejściowe właściciela (telefon, adres, NIP przy JDG) są danymi osobowymi. Dopisać: minimalizację, retencję (np. 90/180/365 dni dla różnych klas artefaktów), ścieżkę usunięcia i politykę prywatności.
3. **Metodologia benchmarku (v0.4 N ma dobrze, ale niekompletnie):** rama pobierania firm (zapytanie, promień, źródło, pozycja w wynikach), wykluczenia (sieciówki, zamknięte, duplikaty), minimalna liczba firm do publikacji mediany (np. n≥10), próg minimalnej liczby opinii dla „top 3 pod względem opinii" (inaczej wygrywa firma z 1 opinią 5.0), częstotliwość odświeżania i etykieta „dane z dnia XX".
4. **Konfiguracja środowiska pomiarowego:** wersja Chromium, wersja Lighthouse, tryb throttlingu (mobile, CPU slowdown, sieć), stan cache, liczba przebiegów i postępowanie na granicy progu (np. LCP 2,49 s vs 2,51 s → flaga `BORDERLINE` lub histereza). Bez tego „3 przebiegi mediany" nie rozwiązuje problemu przełączania się PASS/WARN.
5. **Wykrywanie nakładki na zrzucie mobilnym** traktować jako `WARN` z dołączonym screenshotem do weryfikacji człowieka, nie jako automatyczny `FAIL` (cookie banner i świadoma promocja dają fałszywe alarmy).
6. **Mapa 5 bramek standardu** i jawny wykaz reguł z wagami, warunkami statusów, uzasadnieniem wagi, wpływem biznesowym, klasą determinizmu i kluczem grupowania przyczyn.
7. **Plan kalibracji:** jak wagi mają być weryfikowane wobec zdarzeń kontaktu w 30/60/90 dni, kto zatwierdza zmianę `rules_version`, i jak raport po 30 dniach sygnalizuje zmianę miary.

---

## 4. Proponowany model wyników (jedna, spójna tabela)

Rozdzielić to, co dziś jest wymieszane w jedną „kartę 0–100":

| Miara | Zakres | Kto/w co | Do czego służy |
|---|---|---|---|
| **PWS** — Public Website Score | 0–100 | Wyłącznie automat z publicznej strony (raw + DOM + Lighthouse + SSL/link/higiena) | Benchmark, ranking, audyt na zimno, porównanie przed/po |
| **Local Presence** — osobny moduł | 0–100 (lub profil dowodowy) | Opinie (ze źródłem), dane lokalne, zgodność wizytówki (ręcznie/API) | Raport dla właściciela, „brak strony ≠ zero widoczności" |
| **BRS** — Business Readiness Score | 0–100 | PWS + lista ręczna + diagnoza, miara sukcesu, retencja, jedno źródło prawdy | Dopiero po rozmowie z właścicielem, pakiet wdrożeniowy |
| **Evidence Coverage** | 0–100% | Suma wag reguł z `PASS/WARN/FAIL` / suma wag reguł aplikowalnych | Warunek ważności wyniku, zawsze obok PWS/BRS |

**Reguły porównywalności:**
- `coverage < 60%` → `INSUFFICIENT_EVIDENCE`, wynik nie jest publikowany ani wliczany do benchmarku. **60% to próg roboczy do kalibracji po pierwszych 10–20 audytach** (razem z wagami i progiem 80), nie stała.
- `BLOCKED_BY_ROBOTS`, `BLOCKED_BY_WAF`, `SITE_ERROR` → jawny status audytu + odpowiednie `UNKNOWN` dla reguł zależnych od treści; **żadnego wyniku 100/100 na martwym dowodzie**.
- **Ścieżka „na zimno" przy blokadzie robots.txt:** audytor szanuje robots.txt dla własnego pobierania, więc strona blokująca wszystko wypadnie poniżej progu pokrycia i nie dostanie PWS. Raport nie kończy się jednak kodem technicznym — **sam fakt blokady jest dowodem sprzedażowym** („roboty wyszukiwania i agentów nie widzą twojej firmy") i przechodzi do modułu Local Presence wraz z porównaniem do konkurentów oraz zrzutem/źródłem. Wynik techniczny = `INSUFFICIENT_EVIDENCE`, wynik biznesowy = pełnoprawna diagnoza.
- `UNKNOWN` nie obniża wyniku, ale obniża `coverage` i tym samym może zablokować publikację.
- Jedna przyczyna = jedna kara (`root_cause_group`), ale wiele dowodów z adresami w załączniku.

**Propozycja wag PWS — WYMAGA DECYZJI MARKA, nie jest jeszcze korektą karty standardu:** karta v0.1 deklaruje zgodność ze standardem (15/20/20/20/10/15). Wyrzucenie kategorii ręcznych z automatycznego wyniku **tworzy nową miarę**, a nie tylko przestawia istniejącą — więc nie wolno jej publikować pod etykietą „zgodna ze standardem" bez jawnego zatwierdzenia i nowej mapy 5 bramek → kategorie → reguły. Robocza propozycja do rozmowy: Treść czytelna dla agenta 25 · Konwersja i kontakt na telefonie 25 · Dostępność robotów i indeksacja 15 · Zgodność faktów wewnętrznych 15 · Zaufanie techniczne (SSL, higiena, polityka, linki) 10 · Wydajność w progach 10 = 100. Kategorie ręczne (diagnoza 15, pomiar/retencja 15, wizytówka Google) trafiają do BRS. Alternatywą zachowującą ciągłość ze standardem jest utrzymanie 15/20/20/20/10/15 w BRS i jawne oznaczenie PWS jako podzbioru o własnym mianowniku.

**Mapa klas sprawdzeń (łączy v0.2 A–C i v0.4 N w jedną osiową tabelę):**

| | Stabilne środowiskowo | Zmienne środowiskowo |
|---|---|---|
| **Automat** | HTML/DOM, robots, sitemap, JSON-LD, NAP, linki, SSL, `tel:` | Lighthouse (LCP/CLS/TBT), zrzut mobilny, wykrywanie nakładki |
| **Człowiek** | — (lista kontrolna: obietnica, język klienta, zdarzenia analityki, retencja) | — |

---

## 5. Architektura — rekomendacja

### 5.1 Wybór technologiczny: TypeScript jako domyślny, ale nie blocker

Specyfikacja zostawia wybór między Python/FastAPI a TypeScript. **Rekomenduję TypeScript (Node.js 22 LTS)** jako domyślny wybór:

- `Lighthouse` jest natywną biblioteką Node — w Pythonie i tak trzeba uruchamiać go jako podproces Node, co dokłada komunikację, wersjonowanie i obsługę błędów.
- `Playwright` ma w JS/TS pierwszorzędne API; ten sam runtime obsługuje render DOM, zrzut 390×844 i druk raportu HTML → PDF (`page.pdf()`), bez drugiego silnika PDF.
- Język raportu (HTML + osadzony JSON dowodów) i schematy reguł (`zod`) współdzielą typy z backendem; mniejsza liczba kontraktów do utrzymania.
- Pydantic + FastAPI byłyby świetne, ale wygrywa tu **jednolity runtime dla całego pipeline'u przeglądarkowego**, który jest najbardziej kłopotliwą częścią systemu.

**To nie jest blocker.** Decydujący czynnik to utrzymywalność przez zespół: jeśli Marek/zespół pracuje na co dzień w Pythonie, most do Node dla Lighthouse jest kosztem jednego podprocesu, nie powodem do zmiany stosu. Analityka kalibracyjna może później żyć w notebookach obok backendu TS i nie wymaga Pythona w rdzeniu. Python/FastAPI + Lighthouse jako CLI + Playwright Python to w pełni poprawna alternatywa — pod warunkiem, że izolacja sieciowa i wersjonowanie środowiska zostaną zrealizowane tak samo rygorystycznie.

### 5.2 Układ komponentów (modułowy monolit + jeden proces przeglądarki)

```
        CLI  ──┐
               ├──►  [ Core pipeline library ]  ◄──  Thin HTTP API (Fastify)
     HTTP API ─┘         │  (wspólny kod, bez panelu CRUD)
                         ▼
              1. Intake + walidacja URL
                         ▼
              2. Security gateway  ──►  EGRESS PROXY (egzekwowanie sieci
                         │               na poziomie infra, nie tylko w kodzie)
                         ▼
              3. HTTP crawler (raw HTML, robots.txt, sitemap)
                         ▼
              4. Browser worker (Playwright + Lighthouse; osobny proces/kontener)
                         ▼
              5. Fact extraction & normalization (E.164, adres, godziny, ceny, NIP)
                         ▼
              6. Evidence Bundle (immutable, SHA-256, rules_version, env)
                         ▼
              7. Pure Rule Engine + Scoring  ◄── rules.yaml / bot_registry.yaml (wersjonowane)
                         ▼
              8. Report renderer (HTML one-pager + technical appendix → PDF)
                         ▼
     PostgreSQL (metadane, audyty, wyniki reguł, benchmark)  +  S3 (bundle, HTML, zrzuty, PDF)
```

**Kluczowe zasady architektoniczne:**

1. **Reguły jako dane, nie kod.** Każda reguła w wersjonowanym pliku: `id`, `product` (PWS/BRS/Local), `category`, `weight`, `determinism_class`, `status_conditions` (PASS/WARN/FAIL), `evidence_requirement`, `root_cause_group`, `business_impact`, `rationale`. Silnik punktacji jest **czystą funkcją** `(EvidenceBundle, RulesVersion) → ScoreReport`. Dzięki temu:
   - replay po zmianie wag na starych dowodach bez ponownego crawlowania,
   - łatwa kalibracja i testy „złotych" fixture'ów,
   - raport po 30 dniach wie, czy porównuje tę samą miarę.
2. **Evidence Bundle jako niezmienny artefakt.** Zawiera: docelowy i końcowy URL, datę, `status pobrania`, `rules_version`, `parser_version`, `bot_registry_version`, środowisko (Chromium, Lighthouse, throttling, CPU), surowe odpowiedzi (hash SHA-256, kod, rozmiar, nagłówki, limit rozmiaru), wyekstrahowane fakty, wyniki każdego przebiegu Lighthouse, zrzut mobilny, oraz listę wyników reguł z dowodami i proweniencją. **Nigdy nie nadpisujemy historii** — zmiana to nowy wpis.
3. **Zbieranie dowodów oddzielone od punktacji.** To jedyny sposób, aby jednocześnie mieć determinizm obliczenia, możliwość re-kalibracji i porównywalność v0.1 ↔ v0.3.
4. **Izolacja crawlera na poziomie infrastruktury.** Walidacja A/AAAA, blokada zakresów prywatnych/link-local/multicast/specjalnych IPv4 i IPv6, metadanych chmurowych (`169.254.169.254` itd.), ponowna walidacja **każdego** przekierowania oraz adresów resolution w proxy (ochrona przed DNS rebinding), limity czasu/żądań/bajtów/transferu. Playwright przechodzi przez **to samo proxy** dla wszystkich subresource'ów (obrazy, skrypty, iframe, fonty), z limitem liczby zasobów i wyłączonymi pobieraniem plików. App-level check to warstwa pomocnicza, nie jedyna — egzekwowanie na egress proxy/firewallu jest obowiązkowe.
5. **Kolejka dopiero gdy potrzebna.** Faza 0/1: tabela `jobs` w Postgres + jeden worker, uruchamiana z CLI. Faza 2 (usługa/benchmark 30–100 firm): osobny worker przeglądarki z pulą (np. 2–4 przeglądarki, limit współbieżności na domenę) i kolejką (pg-boss / BullMQ — bez brokerskiej infrastruktury na start). Szacunek: 1 audyt z Lighthouse ×3 przebiegi + 2 podstrony + PDF ≈ 1–3 minuty; 100 firm to 2–5 h pracy przeglądarki, więc asynchroniczność jest nieunikniona w benchmarku, ale nie w v0.1.
6. **Orientacyjny schemat danych (PostgreSQL + JSONB):** `targets`, `audits`, `evidence_bundles` (immutable), `rule_results` (indeks po `audit_id`, `rule_id`, `status`), `rules_versions`, `bot_registry_versions`, `local_presence`, `benchmarks` + `benchmark_members`, `question_measurements` (v0.2), `jobs`. Surowy HTML/zrzuty/PDF w S3 z kluczem `audit_id/sha256`, retencja per klasa.
7. **Testy:** serwery fixture'ów o znanym wyniku (w tym: brak strony, 403 WAF, robots-block, treść tylko po JS, popsuty JSON-LD, sprzeczny NAP, nakładka mobilna), referencyjny korpus RFC 9309 dla parsera robots, macierz SSRF (IPv4/IPv6, link-local, metadata, redirect chain, DNS rebinding), snapshoty punktacji (golden files), test replay determinizmu, test progu pokrycia.

### 5.3 Alternatywy i dlaczego ich nie wybieram

| Alternatywa | Dlaczego nie na start |
|---|---|
| Mikroserwisy (crawler, scoring, raport, benchmark) | 3–5 osób/kontenerów więcej, contracty sieciowe, observability — przy 3 stronach testowych i 10 rozmowach to czysty koszt. Modułowy monolit z osobnym workerem daje tę samą izolację bez kosztu. |
| Panel CRUD + frontend w v0.1 | v0.4 W słusznie z niego rezygnuje. CLI + generowany raport HTML/PDF wystarczą do walidacji sprzedaży. |
| LLM-as-judge / „AI visibility score" | Łamie obietnicę powtarzalności i dowodów. Ocena językowa (obietnica, język klienta) należy do listy człowieka, nie do modelu. |
| Python + FastAPI | **Poprawna alternatywa, nie błąd** — o wyborze decyduje utrzymywalność przez zespół, nie most do Node dla Lighthouse (jeden podproces). TS jest domyślny tylko przy braku preferencji. |
| Baza wektorowa / RAG | Żadnego zastosowania w audycie deterministycznym; nie dodawać. |

---

## 6. Plan realizacji (odwrócona kolejność względem v0.1)

| Faza | Co powstaje | Brama wyjściowa |
|---|---|---|
| **0. Test lejka (przed kodem)** | 10 lokalnych firm: ręczny zrzut wizytówki + 3 twarde błędy + ekran telefonu; 90-sekundowe wideo; NFC/QR; zapis reakcji | Które 3 dowody sprzedają, jaka cena przechodzi, czy audyt w ogóle otwiera rozmowę |
| **1. CLI v0.1 (PWS + Local Presence)** | Modułowy monolit (TS lub Python wg decyzji zespołu), CLI, evidence bundle w plikach/SQLite lub Postgres, HTML+PDF, 3 strony testowe, `rules_version` | Kryteria odbioru z §7; zero fałszywych alarmów krytycznych; replay deterministyczny |
| **2. Usługa i benchmark** | Fastify API, tabela/queue zadań, osobny browser worker, S3, rejestr robotów, historia i alerty zmian | 30–100 firm z jednej branży, metodologia wyboru i odświeżania, coverage gate |
| **3. v0.2 / v0.3** | Wersjonowane pytania przychodowe, serie pomiarów na dozwolonych interfejsach (z jawnymi ograniczeniami), raport miesięczny, kalibracja wag | Korelacja PWS/BRS z kontaktami po 30/60/90 dni, przegląd wag i nowa `rules_version` |

---

## 7. Poprawione kryteria odbioru v0.1

1. **Replay determinism:** ten sam `EvidenceBundle` + `rules_version` daje identyczny `ScoreReport` (bajt w bajt) w testach automatycznych.
2. **Stabilność przy tym samym hashu treści:** ten sam hash treści → identyczne statusy reguł deterministycznych; inny hash (CDN, A/B test, zmiana treści) to **nowy audyt, nie niedeterminizm**. Dla reguł zmiennych raportowana jest wariancja i tolerancja (np. ≤2 pkt), bez ukrywania różnicy.
3. **Integralność dowodów:** każdy `PASS/WARN/FAIL` ma `rule_id`, status, proweniencję, dowód z adresem/fragmentem/wartością, metodę, datę, pewność i zalecenie; `UNKNOWN` nie jest zaliczany jako `FAIL`.
4. **Coverage gate:** wynik niepublikowany poniżej progu pokrycia; statusy `SITE_ERROR / BLOCKED_BY_ROBOTS / BLOCKED_BY_WAF` jawne w raporcie.
5. **Brak strony:** pełnoprawny raport Local Presence z porównaniem do 3 konkurentów ze źródłem danych, nie „0 punktów".
6. **Raport właściciela:** jedna strona / jeden ekran, 3 najważniejsze braki bez żargonu, obraz telefonu 390×844, miara na 30 dni, data i `rules_version`, zero obietnic pozycji/cytowania/wzrostu sprzedaży.
7. **Czas i limity:** audyt w minutach, jawny limit podstron i czasu, każdy status pobrania zapisany.
8. **Bezpieczeństwo:** macierz testów SSRF przyjmuje 100% blokad, także dla Playwright i przekierowań.

---

## 8. Decyzje (z rekomendacją z drugiej rundy review, do zatwierdzenia Markiem)

0. **Kanoniczność pliku (nowy blocker przed §3.1):** wskazać plik źródłowy specyfikacji i ponownie zweryfikować na nim §3.1; na tym etapie nie konsolidować `SPEC.md v1.0`.
1. **Standard:** dołączyć `standard-strony-biznesowej-agentowej-2027-01-01.md` do repo i zrobić mapę 5 bramek → kategorii → reguł przed ustaleniem pierwszej wagi. Bez pliku deklaracja zgodności jest pusta; zmiana karty standardu wymaga jawnej decyzji Marka.
2. **Opinie w v0.1:** wyłącznie ręczny wpis z datą, źródłem i zrzutem jako dowodem; API/licencjonowany dostawca dopiero po weryfikacji warunków.
3. **Próg pokrycia:** 60% jako wartość robocza, kalibrowana po pierwszych 10–20 audytach razem z wagami i progiem 80.
4. **Kolejność:** Faza 0 (10 firm, test lejka) przed jakimkolwiek kodem — prototyp CLI na 3 stronach Marka nie odpowie na pytanie o cenę i reakcję właścicieli.
5. **Zarządzanie wersjami:** `rules_version` zatwierdza Marek; rejestr robotów przegląd raz w miesiącu (tokeny zmieniają się nieregularnie); każda zmiana wag = nowa wersja + adnotacja w raportach porównawczych.

> **Największe ryzyko projektu pozostaje poza architekturą:** dyscyplina, żeby Faza 0 faktycznie odbyła się przed budową narzędzia. Żadna z poprawek technicznych nie zabezpieczy przed sytuacją, w której 10 rozmów pokaże, że właściciele reagują na co innego niż zaplanowano w karcie punktowej.

---

## 9. Co bym zrobił, żeby projekt był naprawdę dobry

Specyfikacja jest już merytorycznie dojrzała. „Naprawdę dobry" nie wymaga więcej reguł, tylko **mniejszego zakresu, ostrzejszego dowodu i zamkniętej pętli uczenia się**. Gdybym prowadził ten projekt od jutra, postawiłbym na siedem rzeczy:

### 9.1 Produktem jest dowód, nie liczba

Właściciel firmy lokalnej nie kupuje wyniku 72/100 — kupuje zaskoczenie: *„nie wiedziałem, że moja strona tak wygląda na telefonie i że bot w ogóle nie widzi mojego cennika"*. Pierwszy ekran raportu to **trzy karty dowodowe na jednym przewijaniu**, bez zakładek:

1. **Opinie i obecność lokalna** — liczba i ocena na tle 3 konkurentów, z datą i ręcznym źródłem + zrzut ekranu.
2. **Telefon 390×844** — prawdziwy zrzut z zaznaczonym miejscem, którego właściciel nie widział (brak przycisku, nakładka, cennik w grafice).
3. **Jeden twardy fakt z adresem** — np. „`tel:` nie istnieje w HTML", „cena tylko w obrazku", „roboty agentowe dostają pusty szkielet".

Wynik 0–100 powinien być **na końcu i w tle** — do benchmarku i porównania po 30 dniach, nie jako nagłówek rozmowy sprzedażowej. Liczba bez dowodu buduje opór, dowód bez liczby buduje zaufanie.

### 9.2 Jedenaście–dwanaście reguł zamiast pełnej karty

Zamiast wdrażać od razu pięć bramek, sześć kategorii i czterdzieści sprawdzeń: wybrać **~12 reguł o najwyższym stosunku wpływu do kosztu i wiarygodności**, które spełniają cztery warunki naraz — są deterministyczne, dają się pokazać w jednym zdaniu, powodują realny brak kontaktu i nie generują fałszywych alarmów:

- status pobrania i HTTP→HTTPS / www, certyfikat, `robots.txt` / `sitemap.xml` / `noindex`,
- `tel:` klikalny i zgodny z NAP, obecność telefonu w raw HTML i w JSON-LD,
- H1 + odpowiedź w pierwszych zdaniach, ceny jako tekst, usługi w tekście,
- raw HTML vs rendered DOM dla telefonu, ceny i opisu usługi,
- `LCP` w progach na medianie z 3 przebiegów, zrzut 390×844 + detekcja nakładki jako `WARN`,
- zepsute linki wewnętrzne, polityka prywatności przy formularzu, NIP/nazwa w stopce.

Wszystko inne (llms.txt, pełna dostępność, analityka, retencja, pytania agentowe, benchmark) **czeka na dane z pierwszych 10–20 audytów**. Każda z tych 12 reguł ma `root_cause_group`, proweniencję dowodu i klucz do mapy bramek — ale liczba reguł rośnie dopiero, gdy są udowodnione przychodowo.

### 9.3 Zamknąć pętlę: czy wynik przewiduje telefony?

To jest jedyna rzecz, która odróżni to narzędzie od ładnego raportu PDF. Specyfikacja słusznie mówi o trzech warstwach (widoczność → konwersja → rezultat), ale trzeba to **uruchomić operacyjnie od pierwszego klienta**:

- każdy audyt dostaje identyfikator, `rules_version`, hash treści i datę;
- właściciel raportuje (lub dostarcza z analityki) zdarzenia kontaktu: telefon, WhatsApp, formularz — z jawnym rozróżnieniem *kliknięcia* od *połączenia* i *formularza* od *klienta*;
- raz w kwartale porównujemy wyniki PWS z kontaktami w 30/60/90 dni i **zmieniamy wagi tylko wtedy, gdy dane temu przeczą**, z nową `rules_version` i adnotacją w starych raportach.

Jeśli po 20 klientach okaże się, że PWS nie rozróżnia firm z wieloma telefonami od firm bez nich — wagi są złe i trzeba je zmienić, nie „poprawiać copy raportu". Ta pętla jest wartością Marka na lata; kod jest tylko jej nośnikiem.

### 9.4 Zbudować rytuał dostarczenia, nie dashboard

Zamiast panelu: powtarzalny format **15-minutowej rozmowy + 90-sekundowego wideo** (opcja: jeden ekran HTML przy nagrywaniu, PDF jako załącznik do faktury) oraz fizyczny haczyk w postaci karty NFC/QR przy ladzie do zbierania opinii — wszystkich klientów, bez zachęt, bez selekcji, bez sugerowania treści, po weryfikacji podstawy prawnej wiadomości follow-up. Sprzedaż opinii otwiera rozmowę, audyt ją uzasadnia, strona i opieka są produktem docelowym. To jest przewaga nad narzędziem, które „tylko robi audyty".

### 9.5 Uczciwość jako przewaga konkurencyjna

Rynek zalewa „AI visibility score" i obietnice cytowania. Marek wygrywa **twardą weryfikowalnością**: każdy punkt ma regułę, dowód, proweniencję, hash, datę i wersję; `UNKNOWN` nie jest `FAIL`; dane konkurentów mają źródło i metodę wyboru; brak pokrycia blokuje publikację wyniku; raport wprost mówi, czego nie mierzy. Gdy konkurent obiecuje pozycję w Google, a Marek pokazuje snapshot z dnia X i mówi „tego nie obiecuję, ale oto trzy rzeczy, które dziś odcinają ci telefony" — wygrywa zaufanie, a nie ranking.

### 9.6 Brak strony jako pierwszorzędna ścieżka, nie przypadek brzegowy

Auto Serwis Łapka nie jest wyjątkiem — to duża część rynku. Raport „0/100" nic nie sprzedaje. Zamiast tego: profil widoczności lokalnej vs trzech konkurentów z miasta, zrzut ich stron na telefonie i konkretna lista „czego nie masz, a oni mają". To szerszy lejek wejścia i łatwiejsza rozmowa niż audyt techniczny strony, której nie ma.

### 9.7 Kolejność z twardymi bramkami wyjścia (kill criteria)

| Faza | Nakład | Brama, bez której nie ruszamy dalej |
|---|---|---|
| **0. Lejek (1–2 tyg., 0 linii kodu)** | 10 firm, ręczny pakiet dowodowy, 90-sekundowe wideo, zapis reakcji i ceny | **≥3/10 właścicieli deklaruje płatny audyt** i wiemy, które 3 dowody wywołały reakcję. Jeśli nie → zmieniamy ofertę, nie budujemy backendu. |
| **1. CLI v0.1** | ~12 reguł, evidence bundle, HTML+PDF, `rules_version`, 3 strony testowe | Replay bajt w bajt, 0 fałszywych alarmów krytycznych, coverage gate, raport na jeden ekran. |
| **2. Usługa + benchmark** | API, browser worker, S3, historia, alerty zmian | Pierwsze 10–20 płatnych audytów + metodologia doboru konkurentów z datą i źródłem. |
| **3. v0.2 / v0.3 + kalibracja** | Pytania przychodowe, serie pomiarów, raport miesięczny, rewizja wag | Korelacja PWS z kontaktami w 30/60/90 dni i zatwierdzona nowa `rules_version`. |

**Czego bym nie robił:** panelu CRUD na start, LLM-as-judge, „AI visibility score", automatycznego scrapingu Google, benchmarku przed pierwszymi płatnymi klientami ani kopiowania amerykańskiej ceny abonamentu od opinii. I jedyna dyscyplina, której żadna architektura nie zastąpi: **Faza 0 musi naprawdę się odbyć przed pierwszym commitem.**

