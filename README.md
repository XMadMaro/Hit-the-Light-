# Hit-the-Light-

Audytor stron biznesowych i agentowych — weryfikacja specyfikacji i przygotowanie do Fazy 0.

**Status:** Faza 0 (test lejka na 10 firmach). Zgodnie z rekomendacją kod audytora, baza danych i panel nie powstają, dopóki 10 rozmów nie potwierdzi popytu i ceny.

## Dokumenty

- [`docs/review-spec-2027-01-01.md`](docs/review-spec-2027-01-01.md) — weryfikacja specyfikacji v0.1 + poprawek v0.2/v0.3/v0.4, propozycja modelu wyników, architektury i planu realizacji (§9: co zrobić, żeby projekt był naprawdę dobry).
- [`faza-0/README.md`](faza-0/README.md) — pakiet Fazy 0: test lejka na 10 lokalnych firmach **przed jakimkolwiek kodem audytora**.

## Faza 0 — szybki start

```bash
python3 faza-0/zbierz-dowody.py --selftest
# uzupełnij faza-0/szablon-firmy.csv (usuń wiersze PRZYKŁAD, wpisz 10 firm)
python3 faza-0/zbierz-dowody.py --csv faza-0/szablon-firmy.csv
```

Dla każdej firmy powstaje pakiet trzech dowodów: `raport-1-ekran.html`, `skrypt-wideo-90s.md`, `dowody.json` (+ miejsce na ręczny zrzut `screenshot.png` 390×844). Reakcje, obiekcje i cenę zapisuj w `faza-0/dziennik-10-firm.csv` według `faza-0/karta-rozmowy-15min.md`.

Brama do Fazy 1: **≥3/10 właścicieli deklaruje płatny audyt**.
