# Karta rozmowy 15 minut + zasady prawne (Faza 0)

## Przygotowanie przed rozmową

- Otwórz `pakiety/NN-nazwa/raport-1-ekran.html` w przeglądarce, ustaw okno tak, żeby **wszystkie trzy karty mieściły się na jednym przewijaniu**.
- Miej w gotowości `skrypt-wideo-90s.md` (tekst dopasowany do faktów tej firmy).
- Sprawdź, czy w `dowody.json` pole `status_pobrania` nie jest `SITE_ERROR` z powodu błędu po naszej stronie. Jeśli jest `BLOCKED_BY_ROBOTS` lub `BLOCKED_BY_WAF` — to **nie błąd**, tylko dowód do omówienia.
- Nie poprawiaj błędów firmy przed rozmową. Diagnostyka ma pokazać stan zastany.

## Scenariusz 15 minut

| Minuta | Co mówić / pokazać | Cel |
|---|---|---|
| 0:00–1:00 | „Dzwonię, bo przygotowałem krótki dowód, jak Pana firmę widzi klient na telefonie i robot wyszukiwania. Zajmie to 15 minut, nie będę nic sprzedawał w trakcie diagnostyki." | Zdjąć obronę, ustawić rolę diagnozy |
| 1:00–4:00 | **Karta 1 — opinie vs 3 konkurentów.** Pokazać liczbę, ocenę, źródło i datę. Zapytać: „Kiedy ostatnio sprawdzał Pan, ile ma Pan opinii względem [konkurent]?" | Lokalny punkt wejścia, który właściciel rozumie natychmiast |
| 4:00–7:00 | **Karta 2 — ekran 390×844.** Przewijać powoli. Zapytać: „Czy z tego ekranu klient od razu wie, co Pan robi, że może Panu zaufać i jak zadzwonić?" | Zaskoczenie własnym widokiem, najsilniejszy dowód wizualny |
| 7:00–10:00 | **Karta 3 — 3 twarde błędy z adresami.** Czytać po jednym, bez żargonu: „telefonu nie da się kliknąć", „ceny są w grafice", „robot nie widzi cennika". Nie oceniać, nie straszyć. | Przenieść z wrażenia na fakt weryfikowalny |
| 10:00–12:00 | „Nie obiecuję pozycji w Google ani cytowania przez AI. Obiecuję pomiar i listę prac. Co z tych rzeczy przeszkadza Panu najbardziej w dostawaniu telefonów?" | Uczciwa granica + oddanie głosu właścicielowi |
| 12:00–14:00 | Zaproponować konkretny następny krok i **cenę audytu jako płatnego wejścia** do ewentualnego wdrożenia. Zapytać wprost: „Czy chce Pan ten audyt jako płatny raport, tak, żebyśmy mieli punkt wyjścia do pomiaru po 30 dniach?" | Zdobyć jednoznaczną decyzję, nie „może później" |
| 14:00–15:00 | Podziękować, zapisać do `dziennik-10-firm.csv`: ocenę reakcji 1–5 dla każdej karty, moment zatrzymania, cenę, decyzję `TAK / NIE / BEZ DECYZJI`. | Kalibracja wag i oferty |

**Jeśli firma nie ma strony:** nie pokazuj „0 punktów". Kartę 1 i 2 zbuduj z wizytówki Google i zrzutów 3 konkurentów z miasta, a w karcie 3 wypisz, czego brakuje względem nich. To jest ścieżka Local Presence, nie audyt techniczny.

**Jeśli strona blokuje roboty (`BLOCKED_BY_ROBOTS` / `BLOCKED_BY_WAF`):** nie próbuj jej obejść. Sam fakt jest dowodem: „roboty wyszukiwania i agentów nie widzą Pana oferty, choć klient z przeglądarki ją widzi". Raport techniczny ma status `INSUFFICIENT_EVIDENCE`, rozmowa-businessowa ma pełną diagnozę.

## Zasady prawne i etyczne (Polska)

**Opinie Google:**
- Prosimy **wszystkich** klientów, nie tylko zadowolonych.
- **Bez zachęt, rabatów i nagród za opinię** i bez selekcji, która zawyża ocenę.
- **Nie sugerujemy treści opinii** ani nie piszemy jej za klienta.
- Karta NFC lub kod QR przy ladzie to fizyczny haczyk; wiadomość po zakończeniu usługi wymaga **weryfikacji podstawy prawnej przed wdrożeniem** — informacja o zakończeniu zlecenia, prośba o opinię i marketing bezpośredni to różne podstawy, a „wiedza klienta" nie jest automatycznie zgodą.
- **Bez masowych SMS-ów/maili do dawnej bazy** bez udokumentowanej zgody na kontakt elektroniczny.
- Dane o opiniach konkurentów w Fazie 0 pochodzą **wyłącznie z ręcznego zrzutu z datą i źródłem**; nie automatyzujemy pobierania z Google ani nie scrapingujemy Maps.

**Dane osobowe (RODO):**
- Materiał dowodowy dotyczy publicznych stron firm, ale zrzuty ekranu i dane właściciela (telefon, adres, NIP przy JDG) mogą być danymi osobowymi. Zbieramy minimum, nie zapisujemy danych klientów końcowych, nie publikujemy pakietów bez zgody właściciela i ustalamy okres retencji (na start: 90 dni dla surowych pakietów Fazy 0).
- Na życzenie właściciela pakiet jest usuwany.

**Komunikacja:**
- Żaden punkt raportu ani rozmowy nie obiecuje pozycji w Google, cytowania przez AI ani wzrostu sprzedaży.
- Porównania z konkurencją wyłącznie na liczbach z podanym źródłem i datą; nie przypisujemy konkurentowi liczby klientów ani telefonów bez danych.
