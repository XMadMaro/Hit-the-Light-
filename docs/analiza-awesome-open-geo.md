# Analiza: cloudapp-dev/awesome-open-geo

**Data:** 2027-01-01 · **Źródło:** https://github.com/cloudapp-dev/awesome-open-geo (CC0-1.0, 14 ★, 43 forków)
**Czym jest:** kuratorowana lista ~60 otwartych projektów GEO (wszystkie OSI-licensed, self-hostable), podzielona na standardy, audyt, monitoring, `llms.txt`, integracje CMS, dostęp crawlerów/logi, agent skills i badania. Nie jest to narzędzie — to **mapa rynku**, z której warto wybrać konkretne klocki.

## Pozycje najbardziej istotne dla nas

| Pozycja | Dlaczego nas to interesuje |
|---|---|
| **[ai-robots-txt/ai.robots.txt](https://github.com/ai-robots-txt/ai.robots.txt)** | Utrzymywany rejestr User-Agentów robotów AI + generowane konfiguracje `robots.txt` / nginx / Caddy / HAProxy. Bezpośrednie uzupełnienie naszego `bot_registry.yaml` z v0.4 M (token, rola, źródło, data weryfikacji). Uwaga: rejestr jest nastawiony na *blokowanie*, my używamy go do **rozróżnienia search / on-demand / training**. |
| **[lord-alfred/ipranges](https://github.com/lord-alfred/ipranges)** | Codziennie aktualizowane zakresy IP per dostawca (OpenAI, Perplexity, Googlebot, Bingbot). **Jedyny wiarygodny sposób potwierdzenia, że rzekomy bot AI nie jest podszycym UA** — i uczciwa alternatywa dla aktywnego podszywania się pod boty, którego nie chcemy (v0.4 M). |
| **[GoAccess](https://github.com/allinurl/goaccess)** + **[device-detector](https://github.com/matomo-org/device-detector)** | Filtrując logi dostępu po UA i weryfikując IP po `ipranges`, dostajemy **dokładne, darmowe statystyki, które roboty realnie odwiedziły i które adresy URL** — bez próbkowania i bez dostawcy. Dokłada się do GA4/GSC/GBP z naszej §6 jako jedyna warstwa „faktycznego zachowania crawli" (za zgodą właściciela na logi). |
| **[jdevalk/specification.website](https://github.com/jdevalk/specification.website)** | Platform-agnostyczna, **źródłowo udokumentowana** lista kontrolna (SEO, dostępność, bezpieczeństwo, agent-readiness) od założyciela Yoast. Najbliższy odpowiednik naszego `standard-strony-biznesowej-agentowej-2027-01-01.md`: wzorzec, jak wiązać regułę z cytowanym źródłem zamiast z opinią. |
| **[IJONIS/geo-lint](https://github.com/IJONIS/geo-lint)** | ~97 reguł zwracających ustrukturyzowane naruszenia + sugerowaną poprawkę per reguła — wzorzec kontraktu wyniku reguły do Fazy 1 (nie skala reguł). |
| **Badania: [KDD 2024 GEO](https://arxiv.org/abs/2311.09735), [Critical Survey 2023–2026](https://arxiv.org/abs/2607.14035), [GEO Risks and Governance](https://arxiv.org/abs/2606.12439), [AutoGEO](https://github.com/cxcscmu/AutoGEO)** | KDD 2024: cytaty, statystyki i cytowalna struktura podnoszą widoczność ~40%, gęstość słów kluczowych prawie nie działa. Survey 2026 ramuje GEO jako **pipeline wieloetapowy (activation → crawling → retrieval → reranking → citation → absorption)** — nasz audyt mierzy *wczesne etapy*, nie cytowania. AutoGEO: preferencje silników trzeba *uczyć się*, nie zgadywać wag. |

**Dwie cenne uwagi samej listy:**
- o narzędziach Agent Skills / MCP: *„treat their scoring as heuristic — none of these are calibrated against a benchmark"* → potwierdza nasz wymóg pętli kalibracji (§9.3),
- o dostępie: *„You cannot be cited by a crawler you blocked, and you cannot tell whether you were crawled without reading logs"* → dokładnie nasza §6 o tym, że bez logów/odczytu właściciela nie da się rzetelnie mówić o ruchu.

## Wniosek zbiorczy po czterech źródłach

| Źródło | Co bierzemy | Czego nie bierzemy |
|---|---|---|
| `Auriti-Labs/geo-optimizer-skill` (1557 ★) | korpus RFC 9309, `access_gate`, wersjonowanie rubryki, metodologia kalibracji | WAF/UA bypass, „Allow all" |
| `geofn-com/open-geo` (5 ★) | triaż `P0/P1/P2`, text-to-HTML | regex SSRF, własny parser robots, błędna taxonomia botów |
| `lemisx/geo-audit` (0 ★) | SPA catch-all na `/llms.txt`, akapity/Q&A | brak SSRF, regex HTML, 20 pkt za `llms.txt` |
| `cloudapp-dev/awesome-open-geo` (mapa) | `ai.robots.txt`, `ipranges` + GoAccess do weryfikacji crawli, sourced checklist, rama pipeline'u | traktowanie listy jako gotowego produktu |

**Pozycjonowanie pozostaje nietknięte:** wśród ~60 projektów **żaden nie mierzy spójności NAP, telefonu, godzin, opinii ani ryzyka błędnej odpowiedzi agenta dla lokalnej firmy**, ani nie produkuje 3-kartowego dowodu dla właściciela. Wszystkie to „strona → score" albo „marka → wzmianki". To dalej potwierdza, że nasza nisza jest pusta — a dane o popycie (≥3/10) nadal nie zostały zebrane, więc Faza 0 bez zmian.
