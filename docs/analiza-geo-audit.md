# Analiza: lemisx/geo-audit + synteza trzech repozytoriów

**Data:** 2027-01-01 · **Źródło:** https://github.com/lemisx/geo-audit
**Werdykt:** najmniejszy z trzech projektów (0 gwiazdek, v0.1.0, ~48 KB, zero zależności runtime), ale ma **dwa drobne, konkretne pomysły warte przejęcia**; jako baza techniczna odpada.

## Czym jest projekt

TypeScript (Node ≥20, bez zależności runtime), MIT, npm `@lemisx/geo-audit`, utrzymywany przez agencję LemisX. CLI + biblioteka: `check` (0–100 w 5 filarach), `generate-llms`, `robots`, eksport text/md/json, `--min-score` jako brama CI. 0–100: AI Bot Access 25 · `llms.txt` 20 · SSR/Crawlability 20 · JSON-LD 15 · Citability 20.

## Co warto wziąć

| Element | Zastosowanie u nas |
|---|---|
| **[`analyzers/llms-txt.ts`](https://github.com/lemisx/geo-audit/blob/main/src/analyzers/llms-txt.ts)** | **Wykrywanie SPA catch-all**: `/llms.txt` zwraca HTTP 200, ale `Content-Type: text/html` albo treść zaczyna się od `<!doctype html` → to nie plik, tylko fallback routera. Ta sama klasa błędu dotyczy `sitemap.xml` i własnych podstron: **200 ≠ istnienie zasobu**. Tani, wartościowy dowód do Fazy 1. |
| **[`analyzers/citability.ts`](https://github.com/lemisx/geo-audit/blob/main/src/analyzers/citability.ts)** | Konkretna, deterministyczna realizacja naszej reguły z §3.4: samowystarczalne akapity odpowiedzi (30–160 słów), listy, tabele, **nagłówki H2/H3 w formie pytań**, hierarchia nagłówków. Do adaptacji na polskie słowa pytające (`ile`, `jak`, `gdzie`, `kiedy`, `czy`, `co`, `dlaczego`, `ile kosztuje`) — a nie na angielskie/tureckie. |
| **Rejestr 10 botów** (`analyzers/robots.ts`) | Poprawnie rozdziela `Claude-SearchBot` (search) od `ClaudeBot` (training) i traktuje `Google-Extended` jako osobny token — **celniej niż `open-geo`**, zgodnie z naszą §3.2 / v0.4 M. |
| **Kształt CLI** | Lekki CLI + API + eksport JSON/MD jako wzorzec Fazy 1 (bez bazy i panelu). |

## Czego NIE brać

1. **[`utils/fetch.ts`](https://github.com/lemisx/geo-audit/blob/main/src/utils/fetch.ts) — brak jakiejkolwiek ochrony SSRF:** dowolny `http/https`, `redirect: "follow"`, zero blokady IP prywatnych/metadata, zero limitu rozmiaru. Trzeci projekt z rzędu potwierdza, że **egress proxy na poziomie infra nie jest opcją**.
2. **Parsowanie HTML regexami** (`html.ts`, `citability.ts`): kruche przy dowolnej kolejności atrybutów i zagnieżdżeniach. Faza 1 potrzebuje prawdziwego parsera (cheerio/parse5 lub lxml/BeautifulSoup); nasz pomocnik Fazy 0 już używa `HTMLParser`.
3. **Wagi 25/20/20/15/20 bez pokrycia dowodów, bez `UNKNOWN`, bez `rules_version`** i z `llms.txt` aż na 20 pkt — dokładnie odwrotność naszych poprawek v0.4 (llms.txt: mała waga, bez sugestii wpływu na widoczność).
4. **Dojrzałość:** 0 gwiazdek, 0 forków, v0.1.0, brak korpusu konformance i kalibracji — nie budujemy na tym.

## Synteza: trzy repozytoria vs nasz projekt

| | `geo-optimizer-skill` | `open-geo` | `lemisx/geo-audit` | **Nasz wyróżnik** |
|---|---|---|---|---|
| Dojrzałość | 1557 ★, 2900+ testów, v6, kalibracja | 5 ★, v0.1.7 | 0 ★, v0.1.0 | 2 PR-y, Faza 0 |
| Mocna strona | Rygor (RFC 9309, access gate, kalibracja) | Triaż przyczyn `P0/P1/P2` | SPA catch-all, akapity/Q&A | **NAP, telefon, godziny, opinie, zrzut 390×844, 3 karty dowodowe, pętla telefonów** |
| Czego nie kopiować | WAF/UA bypass, „Allow all" | regex SSRF, własny parser robots, błędna taxonomia botów | brak SSRF, regex HTML, ciężki `llms.txt` | — |

**Wniosek strategiczny:** żaden z trzech projektów nie robi tego, co jest rdzeniem naszej sprzedaży — *„dlaczego agent podaje zły numer telefonu albo złą godzinę i co naprawić, żeby zadzwonili"*. Wszystkie konkurują na ogólny „AI readiness score", a własna kalibracja najdojrzalszego z nich pokazuje, że taki wynik **nie przewidział cytowań (p = 0.717)**. Nie powinniśmy więc wchodzić w wyścig o „lepszy GEO score"; bierzemy z nich wyłącznie sprawdzone klocki techniczne (korpus konformance, bramę dostępu, triaż przyczyn, wykrywanie SPA catch-all, heurystyki cytowalności) i zostajemy przy wąskim, weryfikowalnym audycie lokalnej firmy. Faza 0 bez zmian; ewentualna decyzja o bazie techniczna dopiero po bramce `≥3/10`.
