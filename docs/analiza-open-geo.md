# Analiza: geofn-com/open-geo

**Data:** 2027-01-01 · **Źródło:** https://github.com/geofn-com/open-geo
**Werdykt:** ciekawe **pomysły do podkradnięcia**, ale **nie fundament** — projekt jest o rząd wielkości mniej dojrzały niż `Auriti-Labs/geo-optimizer-skill` i w kilku miejscach powiela dokładnie błędy, przed którymi nasza specyfikacja się zabezpiecza.

## Czym jest projekt

TypeScript (Node 18+, cheerio, zod, commander, vitest), MIT, v0.1.7, **5 gwiazdek, 0 forków**, ~237 KB. CLI + lokalny serwer MCP (8 narzędzi), model open-core: darmowy audyt jednego URL-a i generatory patchy, komercyjny SaaS `geofn.com` (matryca 4 silników, monitoring, portal agencji). Działa lokalnie bez wysyłania danych.

## Co warto wziąć

| Element | Zastosowanie u nas |
|---|---|
| **[`failure-triage.ts`](https://github.com/geofn-com/open-geo/blob/main/src/analyzers/failure-triage.ts)** | Najlepsza rzecz w repo: typologia przyczyn (`P0_BLOCKER / P1_CRITICAL / P2_MODERATE`), pola `rootCause`, `evidence[]`, `impactScore`, `priorityScore`, `patches[]`. To gotowy wzorzec na nasz v0.4 O (grupowanie przyczyn, wpływ biznesowy, uzasadnienie wagi, zalecenie) i na „3 najważniejsze braki w kolejności wpływu". Świetnie rozróżnia zablokowanie botów **wyszukiwania (P0)** od **treningowych (P2 advisory)** — dokładnie nasza reguła z §3.2 / v0.4 M. |
| **[`retrieval-quality.ts`](https://github.com/geofn-com/open-geo/blob/main/src/analyzers/retrieval-quality.ts)** | Tani, deterministyczny sygnał: **Text-to-HTML ratio**, liczba widocznych słów, self-referencing canonical, rozmiar HTML jako heuristics ryzyka JS-dependency. Dobre, wczesne uzupełnienie naszego sprawdzenia raw-vs-rendered DOM, zanim w Fazie 1 wdrożymy Playwright. (*Nie* przejmujemy ich arbitralnych punktów odjętych za próg.) |
| **[`remediation-generator.ts`](https://github.com/geofn-com/open-geo/blob/main/src/generators/remediation-generator.ts)** | Generowanie gotowych łatek (`robots.txt`, JSON-LD, `llms.txt`) jako etap po audycie. Pasuje do **płatnego wdrożenia po audycie**, nie do v0.1 (gdzie raport ma być dowodem, nie kodem do wklejenia). |
| Stos: TypeScript + cheerio + zod + vitest | Drugi (po naszej rekomendacji) argument, że lekki pipeline TS jest dla tego domeny wygodny. |

## Czego NIE brać — i dlaczego to pouczające

1. **[`lib/security.ts`](https://github.com/geofn-com/open-geo/blob/main/src/lib/security.ts) + `lib/http.ts` — SSRF tylko regexem po nazwie hosta.** Brak rozwiązania DNS, brak walidacji IP, brak ponownej walidacji przekierowań, a Node `fetch()` domyślnie podąża za redirectami → `DNS rebinding` i przekierowanie na `169.254.169.254` przechodzą. Potwierdza to tezę z naszej recenzji: **app-level check to za mało, egress proxy jest obowiązkowe.**
2. **[`analyzers/robots.ts`](https://github.com/geofn-com/open-geo/blob/main/src/analyzers/robots.ts) — własny, uproszczony parser robots.txt.** Nie realizuje RFC 9309 (brak longest-match `Allow`/`Disallow`, `$`, wildcardów, poprawnego rozróżniania grup, limitu 500 KiB). My trzymamy się sprawdzonej biblioteki + korpusu `conformance/robots.json` z `geo-optimizer-skill`.
3. **Błędna klasyfikacja botów w kodzie:** `ClaudeBot` wpisany jako `search` („powers Claude citations"), podczas gdy to bot treningowy, a wyszukiwarkowy jest `Claude-SearchBot`; `Google-Extended` jako `mixed`, choć to osobny token kontroli treningu, nie robot indeksujący. Nasz rejestr z v0.4 M (token, rola, źródło, data weryfikacji) jest bezpieczniejszy niż 14 wpisów na sztywno w pliku TS.
4. **[`core/scorer.ts`](https://github.com/geofn-com/open-geo/blob/main/src/core/scorer.ts) — `visibilityScore` z prob LLM** (60% mention rate + 25% top-3 + 15% citation share) przy jednym modelu i jednym przebiegu. Dokładnie „anegdota, nie pomiar", przed którą ostrzega nasz v0.2 („Jeden pomiar to anegdota", serie z datą i jawną zmiennością).

## Porównanie trzech źródeł

| | Nasz projekt (v0.1 Faza 0) | `geo-optimizer-skill` | `open-geo` |
|---|---|---|---|
| Dojrzałość | 2 PR-y, ~12 reguł | 1557 ★, 2 900+ testów, v6 rubryki, kalibracja | 5 ★, v0.1.7, 10 plików testów |
| Siła | NAP, telefon, opinie, zrzut 390×844, 3 karty dowodowe, sprzedaż | Rygorystyczny silnik GEO, RFC 9309, konformance, access gate | Triaż przyczyn i generowanie patchy |
| Ryzyko przy adopcji | — | Wielkość i WAF/UA-bypass | Regex SSRF, własny parser robots, błędna taxonomia botów |

**Rekomendacja:** z `open-geo` bierzemy wyłącznie **wzorzec triage'u przyczyn i heurystykę text-to-HTML** do Fazy 1; jako ewentualną bazę techniczną rozważamy wyłącznie `geo-optimizer-skill` — i to dopiero po bramce `≥3/10`. Faza 0 bez zmian.
