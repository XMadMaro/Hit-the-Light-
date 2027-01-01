# Analiza: Auriti-Labs/geo-optimizer-skill

**Data:** 2027-01-01 · **Źródło:** https://github.com/Auriti-Labs/geo-optimizer-skill (stan: 2026-12-29)
**Werdykt:** tak, warto — jako **baza klocków i wzorców dla Fazy 1**, nie jako gotowy produkt ani fork całego silnika.

## Czym jest projekt

Open-source silnik GEO/AEO (MIT, Python 3.10+, ~1557 gwiazdek, 189 forków), stojący za hostowanym `geoready.dev`: 0–100 dla gotowości technicznej strony wobec answer engine'ów, 9 kategorii, 27 botów, 47 sprawdzeń treści, 20 komend CLI, biblioteka Python, MCP, GitHub Action, integracja Astro, HTML/PDF, `geo history / diff / monitor / snapshots / citations / perception`. Jawnie deklaruje: *„The score measures technical readiness, not whether an engine will cite you"* — dokładnie nasza granica z v0.1.

## Co jest dla nas najcenniejsze

| Element | Dlaczego nas to interesuje |
|---|---|
| **[Kalibracja październik 2026](https://github.com/Auriti-Labs/geo-optimizer-skill/tree/main/research/calibration-2026-10)** | Pre-rejestracja z hash SHA-256, regresja logistyczna z kontrolą rangi Tranco i długości strony → **OR 0.96 (CI 0.78–1.18), p = 0.717**: wynik GEO *nie przewidział* cytowania w Perplexity. Twardy, cudzy dowód na „nie obiecujemy cytowania" i gotowa metodologia do naszej pętli „PWS ↔ telefony" (§9.3 review). `results.csv` wycofano z powodu możliwej identyfikowalności stron — przykład dobrej higieny RODO. |
| **[`docs/scoring-rubric.md`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/docs/scoring-rubric.md)** | Rubryka v1→v6, `--score-version`, twarda zasada „nie porównujemy wyników między wersjami" i **pomiar skutku zmiany reguł** na 1 244 historycznych audytach (14% zmieniło pasmo, średnia 66,9→70,0). Dojrzała realizacja naszego `rules_version` + adnotacji w raportach porównawczych. |
| **[`access_gate.py`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/src/geo_optimizer/core/access_gate.py)** (rubryka v6) | Brama `blocked / warn / pass` z capem wyniku: HTTP≥400, blokada wszystkich botów cytujących, `noindex`, **pusty shell JS** (mało słów w raw HTML + pusty root). To nasz coverage gate + raw-vs-DOM, tylko dopracowany: odróżnia „wszyscy dostają 403" od „tylko boty dostają 403". |
| **[`conformance/*.json`](https://github.com/Auriti-Labs/geo-optimizer-skill/tree/main/conformance)** | Gotowy, MIT-owy korpus testowy RFC 9309 `robots.json`, `canonical.json`, `jsonld.json`, `sitemap*.json` plus tabela znanych rozbieżności D1–D6 z referencjami RFC 8259 / HTML Standard. 2 900+ testów w całym repozytorium. Oszczędność tygodni przy budowie naszych parserów. |
| **[`docs/ai-bots-reference.md`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/docs/ai-bots-reference.md)** + `models/config.py` | Rejestr 27 robotów w 3 rolach (training / search / on-demand), baza do naszego `bot_registry.yaml` z v0.4 M (własne `źródło`, `data weryfikacji`, `status`). |
| **[`registry.py`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/src/geo_optimizer/core/registry.py)** i `geo history/diff/monitor` | Wzorzec rejestru reguł (`AuditCheck` Protocol, pluginy przez entry points; w serwerze/MCP domyślnie wyłączone ze względów bezpieczeństwa) oraz mechanizm historii i alertów zmian z v0.3. |
| **[`hallucination_bait.py`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/src/geo_optimizer/core/hallucination_bait.py)** | Temat halucynacji jest w tym ekosystemie już rozpoznany, ale ich podejście to wzorce w treści (ang./wł. statystyki bez źródła, twierdzenia absolutne), a nie **sprzeczność NAP / godzin / telefonu w polskiej firmie lokalnej**. Nasza nisza pozostaje ostrzejsza. |

## Czego NIE kopiować

1. **Całego silnika ani forka.** 9 kategorii, 47 checków, MCP, GitHub Action, SERP provider to narzędzie dla ogólnego webu; my w Fazie 1 potrzebujemy ~12 reguł, 3 kart dowodowych, NAP, zrzutu 390×844 i telefonu. Wchłonięcie tego projektu przed bramką `≥3/10` to najprostszy sposób, by utknąć w integracji zamiast w sprzedaży.
2. **`BROWSER_USER_AGENT` do „odzyskiwania" zasobu zablokowanego przez WAF** (`models/config.py`) oraz **aktywnego podszywania się pod `GPTBot`/`ClaudeBot`** w probe CDN. To obchodzenie blokad, sprzeczne z naszą zasadą z v0.4 DVI/M („nie obchodzimy zabezpieczeń"). Kopiujemy *wynik pomiaru*, nie *technikę obejścia*.
3. **Rekomendacji „Allow: all"** w przykładowym `robots.txt` — to wybór polityczny, nie standard; my nadal rozdzielamy roboty wyszukiwania/cytowania od treningowych.
4. **Brandingu.** MIT pozwala używać, modyfikować i sprzedawać kod z zachowaniem nagłówka licencji, ale [`TRADEMARKS.md`](https://github.com/Auriti-Labs/geo-optimizer-skill/blob/main/TRADEMARKS.md) zabrania przedstawiania produktu jako „GeoReady" / „GEO Optimizer" lub sugerowania endorsmentu. Dozwolone jest uczciwe „oparte na GEO Optimizer (Auriti Labs)" z linkiem.

## Wpływ na naszą architekturę

- **Faza 0 bez zmian** — zero kodu, 10 rozmów.
- **Faza 1:** korzystamy z `conformance/*.json`, wzorca `access_gate.py`, rejestru botów i metodologii kalibracji; własny rdzeń zostaje lekki i niezależny.
- **Opcja strategiczna po Fazie 1 (nie przed):** zbudować lokalny moduł jako warstwę nad `geo-optimizer-skill` (Python/FastAPI/CLI) zamiast osobnego silnika GEO — oszczędność ~60–70% pracy technicznej, pełny focus na NAP, telefon, opiniach i zrzucie mobilnym. **Zmienia to też wybór języka:** jeśli idziemy tą drogą, Python przestaje być „alternatywą z mostem do Node", a staje się wyborem naturalnym (Lighthouse zostaje jednym podprocesem). Decyzja dopiero po `≥3/10` i weryfikacji, czy zespół utrzymuje Python.
