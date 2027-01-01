# Wnioski z 5 raportów AI: warsztaty samochodowe w Bytomiu

**Data:** 2027-01-01 · **Materiał:** wklejona rozmowa z modelem AI (audyty ADAR, ASG Serwis, ZAWSERWIS, Sikorskiego 9, Auto Serwis Łapka + pytania o CMS, Next.js i ceny WordPressa)
**Status:** analiza Fazy 0 — nie jest to raport audytora, tylko ocena materiału wejściowego

---

## 1. Werdykt w jednym akapicie

To **najlepszy dowód na tezę całego projektu**, jaki mogliśmy dostać przed pierwszym commitem Fazy 1. Z jednej strony pokazuje, że rynek reaguje na dokładnie te fakty, które zaplanowaliśmy (sprzeczne godziny, literówka w telefonie, robocze pozycje menu, brak godzin na stronie, błędna pinezka na mapie). Z drugiej strony **obnaża wszystkie wady raportu opartego na modelu**: dowolne skale ocen (`3/5`, `3+/5`, `4+/5`, `3,5/5`), brak adresów i hashów dowodów, skonfabulowane liczby i mechanizmy, brak powtarzalności. Nasz audytor nie konkuruje z tym raportem „lepszym promptem" — on go **zastępuje warstwą weryfikowalną**.

---

## 2. Tabela: co model twierdzi, a co da się obronić

| Warsztat | Ocena modelu | Mocne fakty (zgodne z naszymi regułami) | Twierdzenia wymagające weryfikacji / błędy |
|---|---|---|---|
| **ADAR** (Celna 35, od 1999, Bosch) | „3+/5", GEO „mocne 3+/5" | Sprzeczne godziny (8:00–16:00 vs 8:00–17:00, SKP 8:00–18:00/sob.), telefon z dodatkową cyfrą `32 282 31 421`, robocze menu „Kopia bezpieczenstwa Projekty UE 19-10-2026", „Przycisk", powtarzalne frazy pod SEO; z drugiej strony twarde dane: RBG 233,70 zł, tabela opłat SKP | Żaden z faktów nie ma adresu podstrony, fragmentu, daty ani hasha; w razie zakwestionowania przez właściciela nie da się go obronić |
| **ASG Serwis** (Piekarska 122) | „mocne 4/5", „4+/5" | 100% spójności NAP i godzin na własnej stronie, czyste menu, konkretna specjalizacja (DSG/CVT/PowerShift, R134A/R1234YF), jawne wykluczenie aut elektrycznych; luki: brak cennika na WWW, błędy w katalogach (Motointegrator 8:00–16:00, Apple Maps Piekarska 119, zbieżna nazwa Chełmońskiego) | **„ponad 400 opinii w Google"** stoi w sprzeczności z dołączonym fragmentem DobryMechanik: „ocena 5.46 (64 opinii)". Model nie rozróżnił źródła ani nie podał daty |
| **ZAWSERWIS** (Świętej Elżbiety 6) | „3/5" | One-Page bez podstron usługowych, **brak godzin otwarcia na WWW** (są na Instagramie), lakoniczne opisy, wyrazista nisza (BMW M, AMG, RS, Maserati), spójny telefon | „ponad 170 opinii w Google" — bez źródła i daty; fragment `zawserwis.pl` ma „641-902 Bytom" (błąd odczytu), model go wyciszył bez oznaczenia |
| **Sikorskiego 9** | „2/5" | **Telefon i e-mail nie są w tekście**, tylko pod przyciskami; godziny bez dni tygodnia; rozbieżność podmiotów z Czajka-Auto pod tym samym adresem (7:00–17:00 vs 8:00–18:00) | Wyjaśnienie błędnej pinezki jako „klasycznego błędu dopasowania Google" i „wpływu kontekstu rozmowy" to **wymyślony mechanizm przyczynowy**; twierdzenie o „braku mocnej wizytówki GBP" nie ma dowodu |
| **Auto Serwis Łapka** (Witczaka 42) | „3,5/5" | **KOREKTA SPECYFIKACJI:** w v0.1 Łapka była „brak własnej strony jako przypadek brzegowy" — tymczasem **ma `autoserwislapka.pl`** (strona główna + O nas + Kontakt, 24 usługi w jednej liście, duplikaty, brak godzin i cennika). Przypadek „brak strony" trzeba obsadzić inną firmą | „ponad 200 opinii", „Yanosik Warsztaty", „Orły Motoryzacji", „791 668 297" — wiarygodne, ale bez zrzutu/źródła i daty |

**Dodatkowy błąd merytoryczny:** model wnioskuje „WordPress, bo CookieYes" — to nieprawda, CookieYes działa na dowolnym CMS. Typ `AutoRepair` w JSON-LD, `generator` w meta, ścieżki `wp-content` i `wp-json` to sprawdzalne fakty; domysł z „komunikatów formularza" nie jest dowodem.

---

## 3. Siedem wniosków dla projektu

### 3.1 Faza 0 już się partialnie odbyła — ale w wersji „opinia", nie „dowód"
Mamy 5 firm z jednej branży i jednego miasta (dokładnie naszą kohortę), z rozpoznanymi brakami i z pytaniami o cenę. Nie mamy jeszcze: zrzutów 390×844, hashów, dat, adresów fragmentów, weryfikacji liczb opinii ani zapisu reakcji właściciela. **Najbliższy krok: przepuścić te 5 adresów przez `faza-0/zbierz-dowody.py`, dołożyć screenshoty i zweryfikować każdą liczbę z rozmowy** — to daje 5 z 10 firm gotowych z pakietem dowodowym bez nowych rozmów.

### 3.2 Ścieżka decyzji właściciela jest inna niż zakładaliśmy w karcie punktowej
Kolejność pytań w rozmowie: *„czy ta strona jest widoczna?" → „a pod GEO dla agentów?" → „na czym jest zrobiona?" → „a Next.js byłoby lepiej?" → „ile biorą za WordPressa?"*. Czyli **widoczność → AI → technologia → cena**, a nie „błędy techniczne → sprzedaż". To potwierdza układ 3 kart (opinie/widoczność → ekran telefonu → twarde błędy) i wskazuje, że w dzienniku Fazy 0 warto śledzić **czy padło pytanie o koszt i technologię** jako sygnał przejścia do sprzedaży.

### 3.3 Najsilniejsze „haki" to zawsze niespójność faktów, nie ogólna ocena
Wszystkie konkretne zdania, które brzmią jak dowód: godziny 8:00–16:00 vs 17:00, `32 282 31 421`, „Kopia bezpieczenstwa Projekty UE 19-10-2026", brak godzin na WWW, telefon ukryty pod przyciskiem, mapa pokazująca konkurenta. **To są nasze reguły.** W odpowiedzi na nie wprowadzam do `zbierz-dowody.py` dwa nowe twarde sprawdzenia: `godziny_w_tekście` (obecność i rozbieżność przedziałów) oraz `szum_menu` (robocze etykiety i duplikaty w nawigacji).

### 3.4 „Spójność zewnętrzna" jest realnym produktem, ale nie do automatyzacji w v0.1
ASG ma wzorową stronę i jednocześnie błędy w Motointegratorze, Apple Maps i Targeo; Sikorskiego 9 jest mylony z Czajka-Auto; Łapka ma nieaktualne soboty w Motointegratorze. To w pełni potwierdza rozdzielenie **Local Presence Audit ≠ Website Audit** (v0.4 N) i decyzję o ręcznym wpisie danych o opiniach z datą i zrzutem. Obiecywanie automatycznego „porządku w katalogach" bez API/dostępu do wizytówki byłoby nieszczere.

### 3.5 Scalenie ocen modelu z PWS jest niedopuszczalne
`3/5`, `3+/5`, `4+/5`, `3,5/5` powstały bez reguł, wag, progu pokrycia i bez powtarzalności. Mogą służyć **wyłącznie jako hipoteza o kolejności priorytetów** do porównania z naszą karta punktową po audycie 5 adresów — nigdy jako wynik ani jako etykieta w raporcie klienta.

### 3.6 Audytor jest niezależny od stosu — i to jest jego przewaga
Odpowiedź o WordPress vs Next.js jest zdroworozsądkowa (dla lokalnego warsztatu wygrywa treść, NAP i opinie, nie framework), ale zawiera istotne rozróżnienie: „agenci nie premiują Next.js, liczy się gotowy HTML". Dokładnie to mierzymy: raw HTML vs rendered DOM, szum kodu, NAP, JSON-LD, LCP w progach. **Nie oceniamy CMS-a, tylko efekt widoczny dla klienta i agenta** — dzięki temu raport pozostaje wiarygodny zarówno dla	strony na WordPressie, jak i na Next.js, a sprzedaż nie zależy od technologii warsztatu.

### 3.7 Ceny rynkowe dają punkt odniesienia dla ceny audytu
3 500–8 500 zł netto za stronę warsztatu (plus 100–450 zł/mc opieka) to realny kontekst do ustalenia **ceny audytu jako płatnego wejścia do wdrożenia** (np. kilkaset–~1 500 zł, zaliczane na projekt). Nie kopiujemy cennika z modelu ani z podcastu — weryfikujemy go w rozmowach Fazy 0 (mamy kolumnę „zadeklarowana cena").

---

## 4. Konkretne zmiany w pakiecie Fazy 0

1. `faza-0/zbierz-dowody.py`: dodane `godziny_w_tekście` (wykrywa brak godzin albo rozbieżne przedziały do ręcznego rozstrzygnięcia: usługi vs sprzeczność) oraz `szum_menu` (robocze etykiety typu „kopia bezpieczeństwa", „przycisk", „projekty UE" i duplikaty w `<nav>`). Razem: **10 stałych + 1 warunkowe sprawdzenie**.
2. `faza-0/dziennik-10-firm.csv`: dodana kolumna **„czy padło pytanie o cenę / technologię"** (śledzenie przejścia do sprzedaży zgodnie z §3.2).
3. Korekta do zapamiętania: **Auto Serwis Łapka nie jest przypadkiem „brak strony"** — przykłady w `szablon-firmy.csv` są oznaczone jako `PRZYKŁAD` i nie są danymi produkcyjnymi; w Fazie 0 „brak strony" musi wskazać inną firmę.

---

## 5. Co z tym robimy dalej

| Krok | Działanie |
|---|---|
| 1 | Uruchomić `zbierz-dowody.py` na 5 adresach z Bytomia (`adar.bytom.pl`, `asgserwis.pl`, `zawserwis.pl`, `sikorskiego9.pl`, `autoserwislapka.pl`) i uzupełnić zrzuty 390×844 |
| 2 | Zweryfikować ręcznie każdą liczbę z rozmowy (szczególnie 400 / 200 / 170 opinii) — wpisać do `dowody.json` z datą i źródłem |
| 3 | Porównać kolejność braków z naszą karta punktową: czy 3 karty dowodowe pokazują to samo, co model, tylko z dowodem |
| 4 | Dopisać 5 firm do `dziennik-10-firm.csv` jako pierwszą część dziesiątki, zebrać brakujące 5 rozmów |
| 5 | Decyzja o Fazie 1 dopiero po bramce `≥3/10` płatnych audytów |

---

## 6. Halucynacje agentów jako mierzalne ryzyko i pytanie o statystyki wejść

### 6.1 Od „słabej widoczności" do „błędnej odpowiedzi"

Najmocniejsza teza płynąca z rozmowy: **gdy brakuje spójnych danych, agent nie mówi „nie wiem" — uzupełnia lukę z przypadkowego źródła i podaje błędny fakt.** Skutki są biznesowe, nie kosmetyczne: zły numer telefonu, zła godzina zamknięcia, przypisanie klienta do konkurenta. W materiale widać to na Sikorskiego 9 (pod adresem dwa podmioty, telefon ukryty pod przyciskiem, brak JSON-LD → mapa wskazała ZAWSERWIS przy Świętej Elżbiety 6). U Łapki mechanizm jest odwrotny: profil tekstowy jest silny (spójny NAP, 200+ opinii), ale własna strona jest uboga — więc nawet gdy agent trafi numer, nie ma skąd zacytować godzin, ceny ani zakresu usług. **Rozbieżność między kanałami (tekst / mapa / WWW / katalogi) jest tym, co produkuje halucynację.**

Doprecyzowanie co do zapisu: w wklejonym materiale błędna pinezka na mapce dotyczyła **Sikorskiego 9**, nie Łapki; jeśli w bezpośrednim wyszukiwaniu Łapka również wypadała słabo na mapie, tym mocniej potwierdza to tezę — widoczność w jednym kanale nie gwarantuje poprawności w drugim.

**Wniosek produktowy:** „podatność na halucynacje" zasługuje na **osobną sekcję raportu**, mierzoną *deterministycznie* (bez pytania modelu): pola, w których dane są sprzeczne, nieobecne w surowym HTML albo rozbieżne między stroną a ręcznie wpisaną wizytówką + konkretny skutek („agent może podać zły numer / błędną godzinę / wskazać inny podmiot"). Dopiero w v0.2 dodajemy wersjonowane pytania przychodowe i zapisane odpowiedzi jako dowód, że ryzyko się zmaterializowało — z jawnym zastrzeżeniem o zmienności modeli.

### 6.2 Czy da się zdobyć statystyki stron, wejść itp.

**Tak, ale z wyraźnym rozdzieleniem na „audyt na zimno" i „dane za zgodą właściciela" — i z zakazem zgadywania.**

| Źródło | Dostęp | Co realnie daje | Wiarygodność dla małej firmy lokalnej | Użycie w projekcie |
|---|---|---|---|---|
| **GA4 + GTM** | Tylko właściciel (odczyt na żywo lub eksport agregatu) | Sesje, **źródła i strony wejścia**, zdarzenia `tel:` / WhatsApp / formularz | **Wysoka** (prawdziwe dane) | Moduł pełny (BRS), pomiar po 30 dniach, opieka miesięczna |
| **Google Search Console** | Tylko właściciel | Wyświetlenia, kliknięcia, zapytania, CTR, strony wejść z Google | **Wysoka** | Diagnoza zapytań i kalibracja wag |
| **Google Business Profile → Wyniki** | Tylko właściciel | Wyświetlenia wizytówki, kliknięcia „Zadzwoń", „Trasa", „Strona", zdjęcia | **Wysoka** | Local Presence + rozróżnienie telefonu z mapy od telefonu ze strony |
| **Call tracking** | Właściciel (konfiguracja numeru) | Faktyczne połączenia przypisane do kanału/strony | **Wysoka** | Jedyny sposób, by nie mylić kliknięcia `tel:` z rozmową; pętla „PWS ↔ telefony" |
| **Logi serwera / CMS** | Właściciel / host | Prawdziwe żądania, wejścia, błędy 404, boty | **Wysoka** | Weryfikacja crawli i dostępności |
| **Similarweb / Semrush / Ahrefs** | Publicznie (płatne) | *Szacunki* ruchu, udział kanałów, top podstrony | **Niska** dla stron lokalnych (modelowanie z paneli; potrafi się mylić o wielokrotność) | Wyłącznie kontekst z etykietą „szacunek zewnętrzny, metoda, data"; **nigdy w karcie punktowej** |
| **WHOIS / crt.sh / Wayback** | Publicznie | Historia domeny, SSL, poprzednie wersje strony | **Wysoka** (fakty techniczne) | Higiena zaufania i „czy dane były aktualne" |
| **Scraping Google Maps / GBP** | — | Liczba opinii, godziny, pinezka | — | **NIE** — narusza warunki korzystania; wyłącznie ręczny zrzut lub autoryzowane API |
| **Własny skrypt analytics na cudzej stronie** | — | Ruch | — | **NIE** — ingerencja w stronę + zgoda/RODO |

**Wniosek:** prawdziwe wejścia i strony wejścia *są* dostępne, ale **tylko za zgodą i dostępem właściciela** — dokładnie wtedy, gdy przechodzimy z audytu na zimno (PWS) do modułu pełnego (BRS) i opieki miesięcznej. Na zimno nie mamy prawa ani narzędzia, by podać „ile jest wejść"; możemy natomiast zmierzyć, czy warunki sprawiają, że agent poda błędny fakt.

**Zdanie do rozmowy z właścicielem:** *„Nie będę zgadywał, ile masz dziś wejść — pokażę ci miejsca, w których agent może podać zły numer albo złą godzinę. Prawdziwe wejścia, strony wejścia i telefony zobaczymy razem w GA4 i wizytówce Google, kiedy udostępnisz mi odczyt."* To jednocześnie uczciwe, weryfikowalne i naturalnie prowadzi do opieki miesięcznej.
