#!/usr/bin/env python3
"""Faza 0 — pomocnik zbierania trzech dowodów dla 10 lokalnych firm.

Nie jest to audytor ani crawler. Pobiera wyłącznie wskazaną stronę główną,
szanuje robots.txt, nie omija blokad WAF i nie liczy punktów. Celem jest
przygotowanie pakietu dowodowego do 15-minutowej rozmowy i 90-sekundowego wideo.

Użycie:
    python3 faza-0/zbierz-dowody.py --csv faza-0/szablon-firmy.csv
    python3 faza-0/zbierz-dowody.py --interactive
    python3 faza-0/zbierz-dowody.py --selftest

Wymagania: Python 3.10+, wyłącznie biblioteka standardowa.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import ipaddress
import json
import re
import socket
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

WERSJA = "faza-0/0.2"
DOMENA_PL = "twojadomena.pl"  # PODMIEŃ przed pierwszym użyciem zewnętrznym
DO_UZUPELNIENIA = "DO UZUPEŁNIENIA"
UA = f"HitTheLight-Faza0/0.1 (+kontakt: kontakt@{DOMENA_PL})"
MAX_BAJTOW = 1_048_576  # 1 MiB
TIMEOUT_S = 10
MAKS_PRZEKIEROWAN = 3

CENA_RE = re.compile(r"(?<!\d)(\d{1,5}(?:[.,]\d{1,2})?)\s*(?:zł|PLN|złotych)\b", re.I)
GODZINY_RE = re.compile(r"(\d{1,2})[:.](\d{2})\s*[-–—]\s*(\d{1,2})[:.](\d{2})")
TYP_FIRMY_RE = re.compile(
    r"business|organization|autorepair|automotive|store|shop|restaurant|cafe|dentist|clinic|pharmacy|salon|service",
    re.I,
)
SZUM_RE = re.compile(
    r"kopia bezpiecze|projekty ue|przycisk|lorem ipsum|placeholder|nowa strona|do usuniecia|usunac|test123",
    re.I,
)
PLACEHOLDER_RE = re.compile(r"^(?:0+|(\d)\1{5,}|1234\d*)")


def ts() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(dane: bytes) -> str:
    return hashlib.sha256(dane).hexdigest()


def slug(tekst: str, fallback: str = "firma") -> str:
    # Ł/ł nie rozkłada się przez NFKD — zamiana ręczna, żeby nie znikło z nazwy katalogu
    t = tekst.replace("ł", "l").replace("Ł", "L")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii")
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:48] or fallback


def normalizuj_telefon(wartosc: str | None) -> str | None:
    """Normalizacja do E.164 wyłącznie dla poprawnych 9-cyfrowych numerów polskich.

    Celowo odmawiana jest normalizacja numerów o innej długości lub z obcym
    prefiksem: pojedyncza cyfra za dużo (np. 32 282 31 421) nie może cicho
    zamienić się w numer belgijski (+32...), ani 8-cyfrowy numer w australijski
    (+61...). Zwrócone None oznacza „wymaga weryfikacji", nie „błędny numer".
    """
    if not wartosc:
        return None
    s = wartosc.strip()
    if not s:
        return None
    cyfry = re.sub(r"\D", "", s)
    if s.startswith("+"):
        if not cyfry.startswith("48") or len(cyfry) != 11:
            return None
        lokal = cyfry[2:]
    elif s.startswith("00"):
        if not cyfry.startswith("0048") or len(cyfry) != 13:
            return None
        lokal = cyfry[4:]
    else:
        lokal = cyfry
    if len(lokal) != 9 or not lokal.isdigit():
        return None
    if PLACEHOLDER_RE.match(lokal):
        return None
    return "+48" + lokal


class Ekstraktor(HTMLParser):
    """Wyciąga fakty z surowego HTML bez wykonywania JavaScriptu."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.pomijaj = 0
        self._w_pomijanu: list[str] = []
        self.tekst: list[str] = []
        self.h1: list[str] = []
        self._w_h1 = False
        self._bufor_h1: list[str] = []
        self.tel_linki: list[str] = []
        self.mailto_linki: list[str] = []
        self.obrazy: list[tuple[str, str]] = []
        self.meta_robots: list[str] = []
        self.canonical: list[str] = []
        self.jsonld: list[str] = []
        self._w_jsonld = False
        self._bufor_jsonld: list[str] = []
        self.w_naw = 0
        self.nav_linki: list[str] = []
        self._w_naw_link = False
        self._bufor_naw: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in {"script", "style", "noscript", "template"}:
            self.pomijaj += 1
            self._w_pomijanu.append(tag)
            if tag == "script" and "ld+json" in a.get("type", "").lower():
                self._w_jsonld = True
                self._bufor_jsonld = []
            return
        if self.pomijaj:
            return
        if tag == "nav":
            self.w_naw += 1
        elif tag == "a" and self.w_naw:
            self._w_naw_link = True
            self._bufor_naw = []
        if tag == "h1":
            self._w_h1 = True
            self._bufor_h1 = []
            self.tekst.append(" ")
        elif tag == "a":
            href = a.get("href", "").strip()
            if href.lower().startswith("tel:"):
                self.tel_linki.append(href[4:].strip())
            elif href.lower().startswith("mailto:"):
                self.mailto_linki.append(href[7:].strip())
        elif tag == "img":
            self.obrazy.append((a.get("src", ""), a.get("alt", "")))
        elif tag == "meta" and a.get("name", "").lower() == "robots":
            self.meta_robots.append(a.get("content", ""))
        elif tag == "link" and a.get("rel", "").lower() == "canonical":
            if a.get("href"):
                self.canonical.append(a["href"].strip())

    def handle_endtag(self, tag: str) -> None:
        if self._w_jsonld and tag == "script":
            self._w_jsonld = False
            self.jsonld.append("".join(self._bufor_jsonld).strip())
        if tag == "a" and self._w_naw_link:
            self._w_naw_link = False
            etykieta = re.sub(r"\s+", " ", "".join(self._bufor_naw)).strip()
            if etykieta:
                self.nav_linki.append(etykieta)
        if tag == "nav":
            self.w_naw = max(0, self.w_naw - 1)
        if self._w_pomijanu and tag == self._w_pomijanu[-1]:
            self.pomijaj -= 1
            self._w_pomijanu.pop()
            return
        if tag == "h1" and self._w_h1:
            self._w_h1 = False
            self.h1.append(re.sub(r"\s+", " ", "".join(self._bufor_h1)).strip())
        if tag in {"p", "div", "section", "li", "tr", "br", "h1", "h2", "h3", "td", "th"}:
            self.tekst.append(" ")

    def handle_data(self, data: str) -> None:
        if self._w_jsonld:
            self._bufor_jsonld.append(data)
            return
        if self.pomijaj:
            return
        if self._w_naw_link:
            self._bufor_naw.append(data)
        self.tekst.append(data)
        if self._w_h1:
            self._bufor_h1.append(data)

    @property
    def tekst_widoczny(self) -> str:
        return re.sub(r"\s+", " ", "".join(self.tekst)).strip()


def sprawdz_url(url: str) -> urllib.parse.SplitResult:
    """Minimalna higiena SSRF dla pomocnika jednorazowego (nie zastępuje egress proxy)."""
    p = urllib.parse.urlsplit(url)
    if p.scheme not in {"http", "https"} or not p.hostname:
        raise ValueError("Dozwolone wyłącznie adresy http/https z nazwą hosta")
    if p.username or p.password:
        raise ValueError("Adres nie może zawierać loginu/hasła")
    if p.port not in {None, 80, 443}:
        raise ValueError("Dozwolone wyłącznie porty 80 i 443")
    port = p.port or (443 if p.scheme == "https" else 80)
    try:
        rekordy = socket.getaddrinfo(p.hostname, port, type=socket.SOCK_STREAM)
    except socket.gaierror as e:
        raise ValueError(f"Nie udało się rozwiązać nazwy {p.hostname}: {e}") from e
    if not rekordy:
        raise ValueError("Brak rekordów DNS")
    for rec in rekordy:
        ip = ipaddress.ip_address(rec[4][0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if (
            not ip.is_global
            or ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            raise ValueError(f"Zablokowano adres niepubliczny: {ip}")
    return p


@dataclass
class Odpowiedz:
    status: int
    final_url: str
    tresc: bytes
    content_type: str


class BezpiecznyRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, sprawdz_robots_fn: Any) -> None:
        self.licznik = 0
        self.sprawdz_robots_fn = sprawdz_robots_fn

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001, ANN201
        sprawdz_url(newurl)
        if self.licznik >= MAKS_PRZEKIEROWAN:
            raise ValueError(f"Zbyt wiele przekierowań (limit {MAKS_PRZEKIEROWAN})")
        self.licznik += 1
        self.sprawdz_robots_fn(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def pobraz_surowo(url: str) -> Odpowiedz:
    sprawdz_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
        dlugosc = r.headers.get("Content-Length")
        if dlugosc and dlugosc.isdigit() and int(dlugosc) > MAX_BAJTOW:
            raise ValueError(f"Odpowiedź przekracza limit {MAX_BAJTOW} bajtów")
        tresc = r.read(MAX_BAJTOW + 1)
        if len(tresc) > MAX_BAJTOW:
            raise ValueError(f"Odpowiedź przekracza limit {MAX_BAJTOW} bajtów")
        return Odpowiedz(r.status, r.geturl(), tresc, r.headers.get("Content-Type", ""))


def sprawdz_robots(url: str) -> tuple[bool, str, str]:
    """Zwraca (czy_wolno, status_robots, surowa_tresc_lub_powod)."""
    p = urllib.parse.urlsplit(url)
    robots_url = f"{p.scheme}://{p.netloc}/robots.txt"
    try:
        odp = pobraz_surowo(robots_url)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return True, "ROBOTS_ABSENT", "404 — brak robots.txt (pełne dopuszczenie wg RFC 9309)"
        if e.code in {401, 403}:
            return False, "BLOCKED_BY_ROBOTS", f"robots.txt zwraca {e.code} — nie pobieramy strony"
        return False, "SITE_ERROR", f"robots.txt zwraca {e.code}"
    except Exception as e:  # noqa: BLE001
        return False, "SITE_ERROR", f"Nie udało się pobrać robots.txt: {e}"

    if "text/plain" not in odp.content_type.lower() and len(odp.tresc) > 512_000:
        return False, "SITE_ERROR", "Nietypowy lub zbyt duży robots.txt"
    tekst = odp.tresc.decode("utf-8", "replace")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(tekst.splitlines())
    wolno = rp.can_fetch(UA, url)
    return (
        wolno,
        "ROBOTS_OK" if wolno else "BLOCKED_BY_ROBOTS",
        f"robots.txt SHA-256 {sha256(odp.tresc)[:16]} — "
        + ("pobieranie dozwolone" if wolno else "pobieranie zablokowane dla naszego UA"),
    )


@dataclass
class Fakt:
    id: str
    status: str  # PASS | WARN | FAIL | UNKNOWN
    wartosc: str
    dowod: str
    proweniencja: str = "HTTP_CAPTURE"


def analizuj_html(
    html_tresc: str,
    final_url: str,
    telefon_deklarowany: str | None = None,
) -> list[Fakt]:
    """Analiza surowego HTML. Czysta funkcja — testowalna bez sieci."""
    e = Ekstraktor()
    e.feed(html_tresc)
    e.close()
    tekst = e.tekst_widoczny
    p = urllib.parse.urlsplit(final_url)
    fakty: list[Fakt] = []

    # H1
    if len(e.h1) == 1 and e.h1[0]:
        fakty.append(Fakt("h1", "PASS", e.h1[0][:120], "Dokładnie jeden niepusty H1"))
    elif len(e.h1) == 0:
        fakty.append(Fakt("h1", "FAIL", "0", "Brak nagłówka H1 w surowym HTML"))
    else:
        fakty.append(Fakt("h1", "WARN", f"{len(e.h1)}", "Wiele nagłówków H1: " + " | ".join(e.h1[:3])[:160]))

    # meta robots / noindex
    noindex = [m for m in e.meta_robots if "noindex" in m.lower()]
    fakty.append(
        Fakt(
            "meta_robots",
            "FAIL" if noindex else "PASS",
            "; ".join(e.meta_robots) or "brak dyrektywy",
            "noindex na stronie głównej" if noindex else "Brak noindex na stronie głównej",
        )
    )

    # canonical
    if not e.canonical:
        fakty.append(Fakt("canonical", "WARN", "brak", "Brak tagu canonical"))
    else:
        can = e.canonical[0]
        cp = urllib.parse.urlsplit(can)
        zgodny = (cp.netloc.lower() == p.netloc.lower()) and (cp.path in {"", "/"})
        fakty.append(
            Fakt(
                "canonical",
                "PASS" if zgodny else "WARN",
                can[:160],
                "Canonical wskazuje na stronę główną tej domeny" if zgodny
                else "Canonical różni się od adresu końcowego — sprawdź ręcznie",
            )
        )

    # klikalny telefon
    numery = [n for x in e.tel_linki if (n := normalizuj_telefon(x))]
    if numery:
        fakty.append(Fakt("tel_link", "PASS", ", ".join(numery[:3]), "Klikalny link tel: w surowym HTML"))
    elif e.tel_linki:
        fakty.append(
            Fakt("tel_link", "WARN", "; ".join(e.tel_linki[:3]),
                 "Link tel: istnieje, ale numer nie jest poprawnym 9-cyfrowym numerem PL — sprawdź ręcznie")
        )
    else:
        fakty.append(Fakt("tel_link", "FAIL", "brak", "Brak klikalnego linku tel: w surowym HTML"))

    # telefon w tekście (zgodność z danymi wpisanymi ręcznie)
    tel_ref = normalizuj_telefon(telefon_deklarowany)
    if tel_ref:
        cyfry_ref = tel_ref[-9:]
        cyfry_tekst = re.sub(r"\D", "", tekst)
        zgodny = cyfry_ref in cyfry_tekst
        fakty.append(
            Fakt(
                "telefon_w_tekście",
                "PASS" if zgodny else "FAIL",
                tel_ref,
                "Podany telefon występuje w widocznym tekście" if zgodny
                else "Podanego telefonu nie ma w widocznym tekście surowego HTML",
                "MANUAL_INPUT_VS_HTTP_CAPTURE",
            )
        )
        if numery and tel_ref not in numery:
            fakty.append(
                Fakt(
                    "zgodność_tel",
                    "FAIL",
                    f"tel: {', '.join(numery)} vs dane: {tel_ref}",
                    "Numer w linku tel: różni się od numeru wpisanego ręcznie",
                    "MANUAL_INPUT_VS_HTTP_CAPTURE",
                )
            )
    elif firma_telefon := (telefon_deklarowany or "").strip():
        fakty.append(
            Fakt("telefon_w_tekście", "WARN", firma_telefon[:40],
                 "Numer wpisany w arkuszu nie jest poprawnym 9-cyfrowym numerem PL — sprawdź ręcznie",
                 "MANUAL_INPUT")
        )
    else:
        fakty.append(
            Fakt("telefon_w_tekście", "UNKNOWN", "brak danych właściciela",
                 "Wpisz telefon w arkuszu, aby porównać go z treścią", "MANUAL_INPUT")
        )

    # ceny jako tekst vs obrazek
    ceny = CENA_RE.findall(tekst)
    obrazy_cen = [src for src, alt in e.obrazy if re.search(r"cen|pric|cennik", src + " " + alt, re.I)]
    if ceny:
        fakty.append(
            Fakt("ceny_tekst", "PASS", f"{len(ceny)} wzmianek, np. {ceny[0]} zł",
                 "Ceny występują jako tekst w surowym HTML")
        )
    elif obrazy_cen:
        fakty.append(
            Fakt("ceny_tekst", "WARN", f"{len(obrazy_cen)} plików z nazwą sugerującą cennik",
                 "Brak cen w tekście; sprawdź ręcznie, czy cennik jest tylko grafiką")
        )
    else:
        fakty.append(Fakt("ceny_tekst", "WARN", "0", "Brak cen w tekście surowego HTML — sprawdź ręcznie"))

    # JSON-LD
    if not e.jsonld:
        fakty.append(Fakt("jsonld", "FAIL", "brak", "Brak bloków JSON-LD w surowym HTML"))
    else:
        typy: list[str] = []
        bledy: list[str] = []
        telefony_ld: list[str] = []
        for blok in e.jsonld:
            try:
                obj = json.loads(blok)
            except json.JSONDecodeError as exc:
                bledy.append(str(exc)[:80])
                continue
            for node in (obj if isinstance(obj, list) else [obj]):
                if not isinstance(node, dict):
                    continue
                for element in node.get("@graph", [node]) if isinstance(node.get("@graph", []), list) else [node]:
                    if isinstance(element, dict):
                        t = element.get("@type")
                        if isinstance(t, str):
                            typy.append(t)
                        elif isinstance(t, list):
                            typy.extend(str(x) for x in t)
                        if element.get("telephone"):
                            telefony_ld.append(str(element["telephone"]))
        if bledy:
            fakty.append(Fakt("jsonld", "FAIL", f"{len(bledy)} błędów składni", "JSON-LD nie parsuje się: " + bledy[0]))
        elif not typy:
            fakty.append(Fakt("jsonld", "WARN", "brak @type", "Blok JSON-LD bez rozpoznanego typu"))
        elif not any(TYP_FIRMY_RE.search(t) for t in typy):
            fakty.append(Fakt("jsonld", "WARN", ", ".join(typy[:4]), "Brak typu LocalBusiness / podtypu"))
        else:
            zgodny = not (tel_ref and telefony_ld and tel_ref not in
                          [normalizuj_telefon(x) for x in telefony_ld])
            fakty.append(
                Fakt(
                    "jsonld",
                    "PASS" if zgodny else "FAIL",
                    ", ".join(typy[:4]),
                    "Poprawny JSON-LD z typem firmy" + (
                        "" if zgodny else "; telefon w JSON-LD różni się od danych właściciela"
                    ),
                    "MANUAL_INPUT_VS_HTTP_CAPTURE" if tel_ref else "HTTP_CAPTURE",
                )
            )

    # HTTPS
    fakty.append(
        Fakt(
            "https",
            "PASS" if p.scheme == "https" else "FAIL",
            p.scheme,
            "Strona końcowa na HTTPS" if p.scheme == "https" else "Strona końcowa bez HTTPS",
        )
    )

    # Godziny otwarcia jako tekst (obecność i rozbieżność przedziałów)
    przedzialy = sorted({
        f"{int(a):02d}:{b}–{int(c):02d}:{d}"
        for a, b, c, d in GODZINY_RE.findall(tekst)
        if int(a) < 24 and int(c) < 24 and int(b) < 60 and int(d) < 60
    })
    if not przedzialy:
        fakty.append(
            Fakt("godziny_w_tekście", "WARN", "brak",
                 "Brak godzin otwarcia w widocznym tekście — sprawdź stopkę i wizytówkę")
        )
    elif len(przedzialy) == 1:
        fakty.append(
            Fakt("godziny_w_tekście", "PASS", przedzialy[0],
                 "Jeden przedział godzin w widocznym tekście")
        )
    else:
        fakty.append(
            Fakt("godziny_w_tekście", "WARN", " | ".join(przedzialy[:6]),
                 "Wiele różnych przedziałów godzin — sprawdź ręcznie, czy to rozdzielenie usług "
                 "(np. warsztat vs SKP), czy sprzeczność")
        )

    # Czystość nawigacji (robocze etykiety i duplikaty)
    szum = sorted({t for t in e.nav_linki if SZUM_RE.search(t)})
    duplikaty = sorted({t for t, n in Counter(e.nav_linki).items() if n > 1 and len(t) > 2})
    if szum:
        fakty.append(
            Fakt("szum_menu", "FAIL", "; ".join(szum[:4]),
                 "Robocze lub techniczne etykiety w nawigacji")
        )
    elif duplikaty:
        fakty.append(
            Fakt("szum_menu", "WARN", "; ".join(duplikaty[:4]),
                 "Powtórzone pozycje w nawigacji")
        )
    else:
        fakty.append(
            Fakt("szum_menu", "PASS", f"{len(e.nav_linki)} pozycji",
                 "Brak roboczych etykiet i duplikatów w nawigacji")
        )
    return fakty


def jest_do_uzupelnienia(wartosc: str) -> bool:
    """Czy pole jest jawnym znacznikiem „do uzupełnienia ręcznego"."""
    return DO_UZUPELNIENIA in wartosc.upper()


def zbierz_dowody(firma: dict[str, str]) -> dict[str, Any]:
    """Buduje pakiet dowodowy dla jednej firmy; nigdy nie omija blokad."""
    nazwa = firma.get("nazwa", "").strip() or "Bez nazwy"
    url = firma.get("url", "").strip()
    liczba_opinii = firma.get("opinie_liczba", "").strip()
    ocena_opinii = firma.get("opinie_ocena", "").strip()
    zrodlo_opinii = firma.get("opinie_zrodlo", "").strip()
    zweryfikowane = bool(
        liczba_opinii and ocena_opinii and zrodlo_opinii
        and not jest_do_uzupelnienia(liczba_opinii + zrodlo_opinii)
        and "zrzut" in zrodlo_opinii.lower()
    )
    pakiet: dict[str, Any] = {
        "wersja": WERSJA,
        "wygenerowano_utc": ts(),
        "firma": nazwa,
        "miasto": firma.get("miasto", "").strip(),
        "branża": firma.get("branża", "").strip(),
        "telefon_deklarowany": firma.get("telefon", "").strip(),
        "adres_deklarowany": firma.get("adres", "").strip(),
        "opinie": {
            "liczba": liczba_opinii,
            "ocena": ocena_opinii,
            "zrodlo": zrodlo_opinii,
            "status_weryfikacji": "ZWERYFIKOWANE_RECZNIE" if zweryfikowane else "DO_WERYFIKACJI_RECZNIE",
            "proweniencja": "THIRD_PARTY_MANUAL",
            "uwaga": "Dane wpisane ręcznie ze zrzutu z datą; brak automatycznego pobierania z Google.",
        },
        "konkurenci": [],
        "publikacja": {"status_pobrania": "NOT_APPLICABLE", "fakty": [], "proweniencja": "HTTP_CAPTURE"},
        "zrzut_mobilny": {"plik": "screenshot.png", "status": "DO_WYKONANIA_RECZNIE",
                          "instrukcja": "Chrome DevTools → 390×844 → Capture screenshot → zapisz jako screenshot.png w tym katalogu"},
        "score": None,
        "score_uwaga": "Faza 0 nie liczy punktów — testujemy, które dowody sprzedają.",
        "obietnice": "Raport nie obiecuje pozycji w Google, cytowania przez AI ani wzrostu sprzedaży.",
    }
    for i in (1, 2, 3):
        kn = firma.get(f"konkurent{i}", "").strip()
        if kn:
            pakiet["konkurenci"].append({
                "nazwa": kn,
                "url": firma.get(f"konkurent{i}_url", "").strip(),
                "opinie_liczba": firma.get(f"konkurent{i}_opinie", "").strip(),
                "ocena": firma.get(f"konkurent{i}_ocena", "").strip(),
                "proweniencja": "THIRD_PARTY_MANUAL",
            })

    if jest_do_uzupelnienia(url) or jest_do_uzupelnienia(nazwa):
        pakiet["publikacja"]["status_pobrania"] = "DO_UZUPEŁNIENIA"
        pakiet["publikacja"]["uwaga"] = "Wiersz rezerwowy kohorty — uzupełnij nazwę, adres i dane ze zrzutu przed uruchomieniem."
        return pakiet

    if not url or url.upper() in {"BRAK", "BRAK STRONY", "NIE MA"}:
        pakiet["publikacja"]["status_pobrania"] = "NO_WEBSITE"
        pakiet["publikacja"]["uwaga"] = (
            "Brak własnej strony — pełnoprawna ścieżka raportu Local Presence, nie wynik 0/100."
        )
        return pakiet

    wolno, robots_status, robots_opis = sprawdz_robots(url)
    pakiet["publikacja"]["robots"] = {"status": robots_status, "opis": robots_opis}
    if not wolno:
        pakiet["publikacja"]["status_pobrania"] = robots_status
        pakiet["publikacja"]["uwaga"] = (
            "Nie pobieramy strony — audytor szanuje robots.txt. "
            "Sam fakt blokady jest dowodem w rozmowie: roboty agentowe nie widzą tej strony."
        )
        return pakiet

    redirect = BezpiecznyRedirect(lambda u: sprawdz_robots(u))
    opener = urllib.request.build_opener(redirect)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        with opener.open(req, timeout=TIMEOUT_S) as r:
            dlugosc = r.headers.get("Content-Length")
            if dlugosc and dlugosc.isdigit() and int(dlugosc) > MAX_BAJTOW:
                raise ValueError("Odpowiedź przekracza limit 1 MiB")
            tresc = r.read(MAX_BAJTOW + 1)
            if len(tresc) > MAX_BAJTOW:
                raise ValueError("Odpowiedź przekracza limit 1 MiB")
            odp = Odpowiedz(r.status, r.geturl(), tresc, r.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as e:
        pakiet["publikacja"]["status_pobrania"] = "BLOCKED_BY_WAF" if e.code in {401, 403, 429, 503} else "SITE_ERROR"
        pakiet["publikacja"]["uwaga"] = f"HTTP {e.code} — nie omijamy blokady; raportujemy fakt."
        return pakiet
    except Exception as e:  # noqa: BLE001
        pakiet["publikacja"]["status_pobrania"] = "SITE_ERROR"
        pakiet["publikacja"]["uwaga"] = f"Błąd pobrania: {e}"
        return pakiet

    pakiet["publikacja"].update({
        "status_pobrania": "OK",
        "kod_http": odp.status,
        "adres_wejsciowy": url,
        "adres_koncowy": odp.final_url,
        "przekierowania": redirect.licznik,
        "content_type": odp.content_type,
        "rozmiar_bajtow": len(odp.tresc),
        "sha256": sha256(odp.tresc),
        "fakty": [f.__dict__ for f in analizuj_html(
            odp.tresc.decode("utf-8", "replace"), odp.final_url, pakiet["telefon_deklarowany"]
        )],
        "uwaga": "Tylko surowy HTTP. Porównanie z DOM po renderze JS wykonaj ręcznie w DevTools.",
    })
    return pakiet


def _esc(v: Any) -> str:
    return html.escape(str(v if v is not None else "—"), quote=True)


def render_html(p: dict[str, Any], katalog: Path) -> str:
    pub = p["publikacja"]
    status = pub["status_pobrania"]
    fakty = pub.get("fakty", [])
    twarde = [f for f in fakty if f["status"] == "FAIL"]
    uwagi = [f for f in fakty if f["status"] == "WARN"]
    jakosc = [(f["id"], f["status"], f["dowod"]) for f in fakty]
    scr = katalog / "screenshot.png"
    if scr.exists():
        obraz = f'<img src="screenshot.png" alt="Zrzut strony na telefonie 390×844" class="shot">'
    else:
        obraz = (
            '<div class="slot">Brak zrzutu 390×844<br>'
            '<small>DevTools → 390×844 → Capture screenshot → zapisz jako screenshot.png</small></div>'
        )
    kon = "".join(
        f'<li><b>{_esc(k["nazwa"])}</b> — '
        + (f'{_esc(k["opinie_liczba"])} opinii, {_esc(k["ocena"])}/5 '
           if k["opinie_liczba"] and k["ocena"] else "DO WERYFIKACJI RĘCZNEJ ")
        + f'<span class="src">[{_esc(k["proweniencja"])}]</span></li>'
        for k in p["konkurenci"]
    ) or "<li>Brak wpisanych konkurentów — uzupełnij arkusz.</li>"
    opinie = p["opinie"]
    if opinie["status_weryfikacji"] == "ZWERYFIKOWANE_RECZNIE":
        karta1 = (
            f'<div class="big">{_esc(opinie["liczba"])} opinii · {_esc(opinie["ocena"])}/5</div>'
            f'<div class="sub">Źródło: {_esc(opinie["zrodlo"])} <span class="src">[THIRD_PARTY_MANUAL]</span></div>'
        )
    else:
        karta1 = (
            '<div class="big warn">DO WERYFIKACJI RĘCZNEJ</div>'
            '<div class="sub">Liczby opinii nie są zweryfikowane — <b>nie pokazuj tej karty właścicielowi</b>. '
            'Wpisz liczbę, ocenę i źródło ze zrzutu Google Maps z datą. '
            'Twierdzenia z raportów Gemini/Perplexity (np. 400 / 200 / 170) nie są dowodem.</div>'
        )
    lista_twardych = "".join(f'<li><b>{_esc(f["id"])}</b>: {_esc(f["dowod"])}</li>' for f in twarde[:3]) or (
        "<li>Brak błędów krytycznych w surowym HTML — sprawdź zrzut mobilny i DOM po renderze.</li>"
    )
    return f"""<!doctype html>
<html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dowód — {_esc(p['firma'])} | Faza 0</title>
<style>
:root{{--ink:#17202a;--muted:#5d6d7e;--line:#dfe4ea;--bad:#c0392b;--warn:#b9770e;--ok:#1e8449;--bg:#f7f9fb}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--bg)}}
header{{padding:14px 20px;background:#fff;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
h1{{font-size:19px;margin:0}}h2{{font-size:14px;margin:0 0 10px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}}
.meta{{font-size:12px;color:var(--muted)}}main{{padding:16px 20px;max-width:1280px;margin:0 auto}}
.grid{{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:14px;align-items:start}}
.card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px}}
.big{{font-size:30px;font-weight:700;line-height:1.1}}.sub{{font-size:13px;color:var(--muted);margin-top:4px}}
ul{{margin:8px 0 0;padding-left:18px}}li{{margin:5px 0}}.bad{{color:var(--bad)}}.warn{{color:var(--warn)}}.ok{{color:var(--ok)}}
.src{{font-size:11px;color:var(--muted)}}.shot{{width:100%;max-width:280px;border:1px solid var(--line);border-radius:6px;display:block;margin:0 auto}}
.slot{{border:2px dashed var(--line);border-radius:8px;min-height:210px;display:flex;align-items:center;justify-content:center;text-align:center;color:var(--muted);padding:14px;font-size:13px}}
footer{{padding:12px 20px;font-size:12px;color:var(--muted);border-top:1px solid var(--line);background:#fff;margin-top:14px}}
table{{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}}td,th{{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
@media print{{body{{background:#fff}}.card{{break-inside:avoid}}}}
</style></head><body>
<header><h1>{_esc(p['firma'])} — {_esc(p['miasto'])} · {_esc(p['branża'])}</h1>
<div class="meta">FAZA 0 · {_esc(p['wygenerowano_utc'])} · dowód, nie ocena · {_esc(WERSJA)}</div></header>
<main><div class="grid">
<section class="card"><h2>1 · Widoczność lokalna i opinie</h2>
{karta1}
<ul>{kon}</ul></section>
<section class="card"><h2>2 · Ekran telefonu 390×844</h2>{obraz}
<div class="sub">Status pobrania: <b>{_esc(status)}</b> · telefon do wpisania: {_esc(p['telefon_deklarowany'])}</div></section>
<section class="card"><h2>3 · Trzy twarde błędy z adresem</h2>
<ul>{lista_twardych}</ul>
<div class="sub">Warn: {len(uwagi)} · adres końcowy: {_esc(pub.get('adres_koncowy', '—'))}</div>
<table><tr><th>Reguła</th><th>Status</th><th>Dowód</th></tr>
{''.join(f'<tr><td>{_esc(a)}</td><td class="{"bad" if b=="FAIL" else "warn" if b=="WARN" else "ok" if b=="PASS" else ""}">{_esc(b)}</td><td>{_esc(c)}</td></tr>' for a,b,c in jakosc)}
</table></section></div></main>
<footer>{_esc(p['obietnice'])} · Hash treści: {_esc(pub.get('sha256', '—')[:16] or '—')} ·
Zrzut mobilny i porównanie raw HTML vs DOM po renderze JS: krok ręczny (Faza 0).</footer>
</body></html>
"""


def render_wideo(p: dict[str, Any]) -> str:
    pub = p["publikacja"]
    fakty = pub.get("fakty", [])
    twarde = [f for f in fakty if f["status"] == "FAIL"][:3]
    błędy = "\n".join(f"- {f['id']}: {f['dowod']}" for f in twarde) or "- Brak twardych błędów w surowym HTML; pokaż zrzut telefonu i brakujący dowód wizualny."
    kon = p["konkurenci"][0]["nazwa"] if p["konkurenci"] else "konkurenta z tej branży"
    status = pub["status_pobrania"]
    if status == "NO_WEBSITE":
        karta2 = (
            "„Nie ma Pan własnej strony, więc klient porównuje Pana wizytówkę z trzema firmami "
            "w mieście {miasto}. Proszę spojrzeć na zrzut: czy od razu widać zakres usług, "
            "telefon i dowód zaufania bez szukania?”"
        ).format(miasto=p["miasto"])
        karta3 = (
            "Zamiast zera punktów pokazujemy, czego brakuje względem konkurentów, którzy "
            "dziś przejmują telefony: własnej strony z klikalnym telefonem, oferty w tekście "
            "i ceny widocznej na pierwszym ekranie."
        )
    elif status in {"BLOCKED_BY_ROBOTS", "BLOCKED_BY_WAF"}:
        karta2 = (
            "„Status pobrania to {status}. Nie obchodzimy blokady — sam fakt jest dowodem: "
            "roboty wyszukiwania i agentów nie widzą Pana oferty, choć klient z przeglądarki ją widzi.”"
        ).format(status=status)
        karta3 = błędy
    else:
        karta2 = (
            "„To jest Pana strona na typowym telefonie, 390 na 844 piksele. "
            "Proszę spojrzeć na pierwszy ekran: czy widać obietnicę, dowód "
            "i przycisk kontaktu bez szukania?”"
        )
        karta3 = błędy
    blokada_opinii = (
        "\n> **NIE NAGRYWAJ** — liczba i ocena opinii nie zostały zweryfikowane ze zrzutu Google Maps "
        "z datą. Uzupełnij kolumny `opinie_liczba`, `opinie_ocena`, `opinie_zrodlo` w arkuszu i wygeneruj pakiet ponownie.\n"
        if p["opinie"]["status_weryfikacji"] != "ZWERYFIKOWANE_RECZNIE" else ""
    )
    return f"""# Skrypt wideo 90 s — {p['firma']} ({p['miasto']})
{blokada_opinii}
Nagrywaj jeden ekran HTML (`raport-1-ekran.html`), bez klikania po zakładkach.
Tempo: ok. 180 słów = 90 sekund. Ekran przewijasz powoli, palcem lub kółkiem.

| Czas | Ekran | Narracja |
|---|---|---|
| 0:00–0:10 | Karta 1: opinie | „Dzień dobry, Panie [Imię]. Zanim zadzwoniłem, sprawdziłem jak Pana firmę widzi klient na telefonie i jak widzą ją roboty wyszukiwania. Mam trzy konkretne rzeczy, nie opinię.” |
| 0:10–0:35 | Karta 1: liczba i ocena vs {kon} | „Ma Pan {p['opinie']['liczba']} opinii przy ocenie {p['opinie']['ocena']} na tle konkurencji w mieście {p['miasto']}. Źródło i data są w raporcie — to dane wpisane ręcznie, nie automatyczny zrzut z Google.” |
| 0:35–1:00 | Karta 2: zrzut 390×844 | {karta2} |
| 1:00–1:20 | Karta 3: twarde błędy | „{karta3} Każdy fakt ma swój adres i dowód w załączniku.” |
| 1:20–1:30 | Stopka / podsumowanie | „Nie obiecuję pozycji w Google ani cytowania przez AI. Obiecuję pomiar i listę prac. Którą z tych trzech rzeczy naprawiamy najpierw?” |

**Uwaga do Fazy 0:** zanotuj w `dziennik-10-firm.csv`, przy którym zdaniu właściciel się zatrzymał,
przy którym dowodzie był najwyraźniejszy opór, i jaką kwotę podał bez presji.
"""


def wczytaj_csv(sciezka: Path) -> list[dict[str, str]]:
    with sciezka.open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(r) for r in csv.DictReader(f) if (r.get("nazwa") or "").strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Faza 0 — pakiet trzech dowodów dla lokalnej firmy")
    ap.add_argument("--csv", type=Path, help="Arkusz firm (szablon-firmy.csv)")
    ap.add_argument("--interactive", action="store_true", help="Wprowadź jedną firmę interaktywnie")
    ap.add_argument("--out", type=Path, default=Path("faza-0/pakiety"), help="Katalog wyjściowy")
    ap.add_argument("--selftest", action="store_true", help="Uruchom testy czystych funkcji (bez sieci)")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    if args.csv:
        firmy = wczytaj_csv(args.csv)
    elif args.interactive:
        pola = [
            ("nazwa", "Nazwa firmy"), ("miasto", "Miasto"), ("branża", "Branża"),
            ("url", "Adres strony (albo wpisz BRAK STRONY)"), ("telefon", "Telefon z wizytówki"),
            ("adres", "Adres firmy"), ("opinie_liczba", "Liczba opinii Google (ręcznie)"),
            ("opinie_ocena", "Ocena Google (ręcznie)"),
            ("opinie_zrodlo", "Źródło i data, np. 'zrzut Google Maps, 2027-01-05'"),
        ]
        for i in (1, 2, 3):
            pola += [
                (f"konkurent{i}", f"Konkurent {i} — nazwa"),
                (f"konkurent{i}_url", f"Konkurent {i} — URL"),
                (f"konkurent{i}_opinie", f"Konkurent {i} — liczba opinii"),
                (f"konkurent{i}_ocena", f"Konkurent {i} — ocena"),
            ]
        firma = {}
        for klucz, etykieta in pola:
            firma[klucz] = input(f"{etykieta}: ").strip()
        firmy = [firma]
    else:
        ap.print_help()
        return 1

    for idx, firma in enumerate(firmy, 1):
        if jest_do_uzupelnienia(firma.get("nazwa", "")) or jest_do_uzupelnienia(firma.get("url", "")):
            print(f"[{idx}/{len(firmy)}] {firma.get('nazwa', '').strip()}: DO UZUPEŁNIENIA — pomijam (brak adresu / danych)")
            continue
        p = zbierz_dowody(firma)
        katalog = args.out / f"{idx:02d}-{slug(p['firma'])}"
        katalog.mkdir(parents=True, exist_ok=True)
        (katalog / "dowody.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
        (katalog / "raport-1-ekran.html").write_text(render_html(p, katalog), encoding="utf-8")
        (katalog / "skrypt-wideo-90s.md").write_text(render_wideo(p), encoding="utf-8")
        twarde = [f["id"] for f in p["publikacja"].get("fakty", []) if f["status"] == "FAIL"]
        print(f"[{idx}/{len(firmy)}] {p['firma']}: {p['publikacja']['status_pobrania']} · FAIL: {', '.join(twarde) or 'brak'}")
        print(f"    → {katalog}")
        print("    → uzupełnij screenshot.png i opiniony z wizytówki, jeśli jeszcze nie wpisane")
    return 0


def selftest() -> int:
    """Testy czystych funkcji — bez sieci i bez wyjątków dla localhost."""
    assert normalizuj_telefon("tel. 22 123 45 67") == "+48221234567"
    assert normalizuj_telefon("+48 600 100 200") == "+48600100200"
    assert normalizuj_telefon("0048 22 345 67 89") == "+48223456789"
    assert normalizuj_telefon("000 000 000") is None
    assert normalizuj_telefon("123 456 789") is None
    # Błędy wykryte w tabeli Perplexity: nie wolno cicho zmieniać prefiksu kraju
    assert normalizuj_telefon("32 282 31 421") is None
    assert normalizuj_telefon("61 070 070") is None

    html_ok = """<html><head><title>X</title><link rel="canonical" href="https://x.pl/">
    <script type="application/ld+json">{"@type":"AutoRepair","telephone":"+48 22 123 45 67"}</script>
    </head><body><nav><a href="/">Start</a><a href="/uslugi">Usługi</a><a href="/kontakt">Kontakt</a></nav>
    <h1>Serwis samochodowy Warszawa</h1><p>Zadzwoń 22 123 45 67.
    Przegląd od 150 zł. Czynne pon.–pt. 8:00–16:00.</p>
    <a href="tel:+48221234567">Zadzwoń</a></body></html>"""
    f = {x.id: x.__dict__ for x in analizuj_html(html_ok, "https://x.pl/", "22 123 45 67")}
    assert f["h1"]["status"] == "PASS"
    assert f["tel_link"]["status"] == "PASS"
    assert f["telefon_w_tekście"]["status"] == "PASS"
    assert f["ceny_tekst"]["status"] == "PASS"
    assert f["jsonld"]["status"] == "PASS"
    assert f["meta_robots"]["status"] == "PASS"
    assert f["godziny_w_tekście"]["status"] == "PASS"
    assert f["szum_menu"]["status"] == "PASS"

    html_bad = """<html><head><meta name="robots" content="noindex,nofollow">
    <script type="application/ld+json">{broken</script></head>
    <body><nav><a href="/">Start</a><a href="/x">Kopia bezpieczeństwa Projekty UE 19-10-2026</a>
    <a href="/y">Przycisk</a></nav>
    <h1>A</h1><h1>B</h1><p>Cennik w grafice; warsztat 8:00–16:00, SKP 8:00–18:00</p>
    <img src="cennik.png" alt="cennik"></body></html>"""
    g = {x.id: x.__dict__ for x in analizuj_html(html_bad, "http://x.pl/", "22 123 45 67")}
    assert g["h1"]["status"] == "WARN"
    assert g["meta_robots"]["status"] == "FAIL"
    assert g["tel_link"]["status"] == "FAIL"
    assert g["ceny_tekst"]["status"] == "WARN"
    assert g["jsonld"]["status"] == "FAIL"
    assert g["https"]["status"] == "FAIL"
    assert g["godziny_w_tekście"]["status"] == "WARN"
    assert g["szum_menu"]["status"] == "FAIL"

    p = zbierz_dowody({"nazwa": "Test", "url": "BRAK STRONY"})
    assert p["publikacja"]["status_pobrania"] == "NO_WEBSITE"
    assert p["score"] is None

    # Ścieżki sieciowe testowane z mockiem — bez realnych żądań
    from unittest.mock import MagicMock, patch

    with patch("__main__.sprawdz_robots", return_value=(False, "BLOCKED_BY_ROBOTS", "test")):
        assert zbierz_dowody({"nazwa": "X", "url": "https://x.pl/"})["publikacja"]["status_pobrania"] == "BLOCKED_BY_ROBOTS"

    class _FakeResp:
        status = 200
        headers = {"Content-Type": "text/html"}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def geturl(self):
            return "https://x.pl/"

        def read(self, n=-1):
            return html_ok.encode("utf-8")

    fake_opener = MagicMock()
    fake_opener.open.return_value = _FakeResp()
    with patch("__main__.sprawdz_robots", return_value=(True, "ROBOTS_OK", "test")), \
         patch("urllib.request.build_opener", return_value=fake_opener):
        ok = zbierz_dowody({"nazwa": "X", "url": "https://x.pl/", "telefon": "22 123 45 67"})
    assert ok["publikacja"]["status_pobrania"] == "OK"
    assert ok["publikacja"]["sha256"] == sha256(html_ok.encode("utf-8"))
    assert {f["id"] for f in ok["publikacja"]["fakty"] if f["status"] == "FAIL"} == set()

    err = urllib.error.HTTPError("https://x.pl/", 403, "Forbidden", {}, None)
    fake_opener.open.side_effect = err
    with patch("__main__.sprawdz_robots", return_value=(True, "ROBOTS_OK", "test")), \
         patch("urllib.request.build_opener", return_value=fake_opener):
        waf = zbierz_dowody({"nazwa": "X", "url": "https://x.pl/"})
    assert waf["publikacja"]["status_pobrania"] == "BLOCKED_BY_WAF"

    # Brak zweryfikowanych opinii blokuje pokazanie karty 1 i nagrania; wiersz rezerwowy nie dotyka sieci
    assert ok["opinie"]["status_weryfikacji"] == "DO_WERYFIKACJI_RECZNIE"
    assert "NIE NAGRYWAJ" in render_wideo(ok)
    zw = zbierz_dowody({
        "nazwa": "X", "url": "BRAK STRONY", "opinie_liczba": "64", "opinie_ocena": "5.46",
        "opinie_zrodlo": "zrzut Google Maps, 2027-01-05",
    })
    assert zw["opinie"]["status_weryfikacji"] == "ZWERYFIKOWANE_RECZNIE"
    assert "DO WERYFIKACJI" not in render_html(zw, Path("/tmp"))
    rezerwowy = zbierz_dowody({"nazwa": "DO UZUPEŁNIENIA 06", "url": DO_UZUPELNIENIA})
    assert rezerwowy["publikacja"]["status_pobrania"] == "DO_UZUPEŁNIENIA"

    print("selftest: OK (normalizacja, 10 stałych + 1 warunkowe sprawdzenie HTML, robots/WAF/OK z mockiem, brak strony, blokada niezweryfikowanych opinii)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
