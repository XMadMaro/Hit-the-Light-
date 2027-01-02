# Strategia produktowa v1: system wykrywania i naprawy problemów lokalnej firmy

**Data:** 2027-01-01 · **Status:** decyzja kierunkowa (przed weryfikacją popytu)
**Powiązane:** `docs/review-spec-2027-01-01.md`, `docs/wnioski-raporty-bytom-2027-01-01.md`, `docs/analiza-geo-optimizer-skill.md`, `docs/analiza-open-geo.md`, `docs/analiza-geo-audit.md`, `docs/analiza-awesome-open-geo.md`, `faza-0/README.md`

---

## 1. Reframe (najważniejsza decyzja)

**Nie budujemy kolejnego narzędzia wystawiającego ocenę „widoczności w AI".** Budujemy **system wykrywania i naprawiania problemów, przez które lokalna firma traci widoczność, wiarygodność i potencjalne kontakty**.

| | Odrzucone | Przyjęte |
|---|---|---|
| Co sprzedajemy | wykres, 0–100, „AI visibility" | dowód konkretnego błędu + naprawa + opieka |
| Język oferty | GEO, AEO, cytowania, answer engines | „czy klient znajdzie firmę, zadzwoni i nie dostanie złej godziny" |
| Co jest produktem | raport punktowy | **Audyt → naprawa → opieka miesięczna** |
| Rola agentów AI | cel optymalizacji | **kanał ryzyka** (przy sprzecznych danych podaje zły numer / godzinę / konkurenta) |

Agent AI pozostaje w diagnozie jako *nośnik skutku* („klient zapyta asystenta i usłyszy błędny numer"), ale nie jest ani nazwą produktu, ani obietnicą. To dokładnie §6 wniosków z Bytomia: sprzeczność danych → halucynacja → stracony telefon.

## 2. Dane, które mamy (i czego nie mamy)

| Obszar | Status | Dowód |
|---|---|---|
| Istnienie problemu | **Potwierdzone** | 10 unikalnych bytomskich warsztatów z Gemini + Perplexity: rozbieżne godziny (8:00–16:00 vs 8:00–17:00), `32 282 31 421`, robocze menu „Kopia bezpieczenstwa Projekty UE 19-10-2026", brak godzin na WWW, telefon pod przyciskiem, błędna pinezka na mapie |
| Luka produktowa | **Obiecująca** | ~60 projektów w `awesome-open-geo` + 4 przeanalizowane silniki: żaden nie łączy NAP/telefonu/godzin/opinii/widoku mobilnego z raportem dowodowym dla właściciela |
| Gotowość do zapłaty | **Niepotwierdzona** | 0 udokumentowanych rozmów sprzedażowych, 0 płatnych audytów |

Raporty Gemini/Perplexity **nie są bazą danych** (zawierają konfabulacje, np. „400 opinii" ASG vs „64 opinie" w dołączonym źródle) — są wyłącznie *źródłem hipotez do weryfikacji deterministycznej*.

## 3. Trzy etapy z twardymi bramkami

### Etap 1 — udowodnić jakość diagnozy (przed rozmowami)
1. **Etap 1a (zrobione):** naprawa normalizacji telefonów w `zbierz-dowody.py` — przed poprawką `32 282 31 421` stawało się `+3228231421` (Belgia), a `61 070 070` → `+61070070` (Australia). Teraz oba dają `None` = „wymaga weryfikacji", a nie fałszywy dowód.
2. **Etap 1b:** zamknięta kohorta 10 bytomskich warsztatów (`faza-0/kohorta-bytom.csv`, zasady w `faza-0/ETAP-1b.md`) — ręcznie potwierdzić status 5 niepewnych stron, zebrać liczby i oceny opinii ze zrzutów z datą (nie z raportów AI: 400 / 200 / 170), dołożyć zrzuty 390×844 i uruchomić skrypt. Próba celowa, nie reprezentatywna.
3. **Brama:** zero fałszywych alarmów w punktach krytycznych; każdy brak ma adres, fragment, datę i proweniencję; `UNKNOWN` nie udaje `FAIL`.

### Etap 2 — sprawdzić, czy ludzie kupują
- Trzy karty dowodowe na jednym ekranie + 90-sekundowe wideo + 15-minutowa rozmowa (`faza-0/karta-rozmowy-15min.md`).
- **Nie pytać „czy się podoba"** — przedstawić konkretną ofertę płatnego audytu jako wejścia do naprawy i opieki.
- Zapis w `dziennik-10-firm.csv`: reakcja 1–5 na każdą kartę, moment zatrzymania, zadeklarowana cena, pytanie o cenę/technologię, decyzja `TAK / NIE / BEZ DECYZJI`.

### Etap 3 — decyzja o budowie
| Wynik | Działanie |
|---|---|
| **≥3/10 płatnych audytów** | Budujemy v1 (warstwa lokalna + silnik dowodowy + GEO z gotowych komponentów) |
| **1–2** | Poprawiamy ofertę i karty dowodowe, nie technologię |
| **0** | Zmiana kierunku lub segmentu |

## 4. Cztery korekty do planu (żeby Etap 1 i model biznesowy wytrzymały)

1. **Etap 1 zaczyna się od higieny normalizacji, nie od masowego runu** — pokazano w Etapie 1a: bez tej poprawki narzędzie samo produkowałoby błędy, które chcemy zdemaskować u innych.
2. **Nie usuwać warstwy agentowej z diagnozy, tylko zmienić jej nazewnictwo.** „Ryzyko błędnej odpowiedzi agenta" (zły numer, zła godzina, zła firma na mapie) jest najsilniejszym dowodem sprzedażowym — pod warunkiem, że mówimy o nim językiem skutku dla klienta, nie „GEO score".
3. **Opieka miesięczna wymaga prawdziwego pomiaru kontaktów**, inaczej po 2–3 miesiącach staje się „kolejnym PDF-em". W ofercie od początku: odczyt z GA4 + GSC + Wyników wizytówki (za zgodą właściciela), logi z `GoAccess` + `ipranges` dla crawli, **jedna zmiana na miesiąc** i korelacja z telefonami (call tracking tam, gdzie ma sens). Kliknięcie `tel:` nie jest połączeniem, formularz nie jest klientem.
4. **Zapisać metodę wyboru 10 firm**, zanim policzymy jakąkolwiek medianę. Obecna kohorta powstała z rozmów z dwoma modelami — to kohorta testowa, nie rama benchmarku. Przy benchmarku (v0.3) podajemy źródło, zapytanie, promień, datę i wykluczenia.

**Granice prawne bez zmian:** ręczny wpis opinii z datą i zrzutem; bez automatycznego scrapingu Google; bez masowych SMS-ów bez zgody; bez selekcji i nagród za opinie; dane JDG i zrzuty traktowane zgodnie z RODO.

## 5. Architektura docelowa (nie budujemy silnika GEO od zera)

```
Nasza platforma
├── Warstwa lokalnych danych   NAP, telefony, godziny, usługi, ceny, opinie, katalogi (ręcznie/za zgodą)
├── Silnik dowodowy            HTTP + rendered DOM, JSON-LD, zrzut 390×844, raw-vs-DOM,
│                              proweniencja, hash SHA-256, coverage gate, historia, rules_version
├── Warstwa GEO                sprawdzone komponenty open source (conformance RFC 9309,
│                              access_gate, rejestr botów) — bez WAF/UA bypass
└── Produkt dla klienta        3 karty dowodowe, priorytety napraw, opieka, pomiar kontaktów
```

- **Modułowy monolit + osobny worker crawlera/przeglądarki + egress proxy**, PostgreSQL na metadane i wyniki, magazyn obiektów na niezmienne pakiety dowodów, CLI i wąskie API bez panelu CRUD na start.
- **Reguły jako wersjonowane dane**, punktacja jako czysta funkcja `(EvidenceBundle, rules_version) → ScoreReport` → replay i re-kalibracja wag na starych dowodach bez ponownego crawlowania.
- **Język:** decyzja po bramce `≥3/10` i po wyborze, czy warstwę GEO opieramy na `geo-optimizer-skill` (Python → wtedy Python naturalny, Lighthouse jako podproces) czy zostajemy przy lekkim własnym rdzeniu (TypeScript). Niezależnie od wyboru: egress proxy na poziomie infra i prawdziwy parser HTML są obowiązkowe.

## 6. Ostateczna rekomendacja

**Warto kontynuować — najpierw jako produkt usługowy wspierany własnym narzędziem, nie jako SaaS.** Nie wydajemy teraz na rozbudowę technologii. Najbliższy krok: **10 zweryfikowanych raportów demonstracyjnych z już zebranych adresów + 10 rozmów sprzedażowych**, które rozstrzygną, czy ktoś rzeczywiście kupuje.
