# -*- coding: utf-8 -*-
"""Generatory fragmentów HTML z danych JSON. Wspólne dla build.py i testu."""
import json

DOMYSLNE = ("rot", "dy", "kolor", "grzebien", "odbicie", "skrzydlo")

def uzupelnij(o, i):
    """Brakujące parametry wyglądu liczone z pozycji — strona działa nawet bez nich."""
    w = dict(o)
    w.setdefault("foto", None)
    if w["foto"]: w["foto"] = str(w["foto"]).lstrip("/")
    w.setdefault("rot", round(((i * 37) % 9) * 0.6 - 2.4, 1))
    w.setdefault("dy", (i * 13) % 9 - 4)
    w.setdefault("kolor", i % 3)
    w.setdefault("grzebien", (i * 7) % 2)
    w.setdefault("odbicie", (i * 5) % 2)
    w.setdefault("skrzydlo", (i * 11) % 2)
    kolejnosc = list(o.keys()) + [k for k in ("imie", "glos", "foto") + DOMYSLNE if k not in o]
    return {k: w[k] for k in kolejnosc}

def chor_js(d):
    osoby = [uzupelnij(o, i) for i, o in enumerate(d["chor"])]
    linie = ",\n    ".join(json.dumps(o, ensure_ascii=False) for o in osoby)
    glowy = "{" + ",".join("'%s':[%s]" % (k, ",".join("%.3f" % x for x in v)) for k, v in d.get("kadry_glow", {}).items()) + "}"
    return ("var CHOR=[\n    " + linie + "\n  ];",
            "var DYR=" + json.dumps(d["dyrygentka"], ensure_ascii=False) + ";",
            "var GLOWY=" + glowy + ";")

def sciezka(x):
    return str(x or "").lstrip("/")

def mniejszy(plik, szerokosc, sizes):
    """Atrybuty srcset i sizes, jesli obok pliku lezy jego mniejsza wersja.
    Dzieki temu telefon nie pobiera zdjec w rozmiarze na duzy ekran."""
    import os
    plik = sciezka(plik)
    if not plik:
        return ""
    baza, roz = os.path.splitext(plik)
    maly = "%s-%d%s" % (baza, szerokosc, roz)
    katalog = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(katalog, maly)):
        return ""
    duza = 0
    try:
        from struct import unpack
        with open(os.path.join(katalog, plik), "rb") as f:
            dane = f.read()
        i = 2
        while i < len(dane) - 9:
            if dane[i] != 0xFF:
                i += 1
                continue
            m = dane[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                duza = unpack(">H", dane[i + 7:i + 9])[0]
                break
            i += 2 + unpack(">H", dane[i + 2:i + 4])[0]
    except Exception:
        duza = 0
    if not duza or duza <= szerokosc:
        return ""
    return ' srcset="%s %dw, %s %dw" sizes="%s"' % (maly, szerokosc, plik, duza, sizes)

def _koncerty_lista(d):
    """Czyta koncerty z pliku tresci i zwraca dwie listy: przyszle i minione.
    Wydarzenie jest najblizsze do konca swojego dnia. Termin bez dokladnej daty
    (np. "wiosna 2027") trafia na koniec najblizszych."""
    import datetime
    dzis = datetime.date.today()
    przyszle, minione = [], []
    for k in d.get("koncerty", []):
        surowa = (k.get("data") or "").strip()
        data = None
        if surowa:
            try:
                data = datetime.date(*[int(c) for c in surowa.split("-")])
            except (ValueError, TypeError):
                data = None
        (przyszle if (data is None or data >= dzis) else minione).append((data, k))
    przyszle.sort(key=lambda w: (w[0] is None, w[0] or datetime.date.max))
    minione.sort(key=lambda w: w[0] or datetime.date.min, reverse=True)
    return przyszle, minione


MIESIACE = ("stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
            "sierpnia", "wrze\u015bnia", "pa\u017adziernika", "listopada", "grudnia")
DNI = ("poniedzia\u0142ek", "wtorek", "\u015broda", "czwartek", "pi\u0105tek", "sobota", "niedziela")


GRZEBIEN = ('<svg class="konc-grzebien" viewBox="0 0 32 15" aria-hidden="true">'
            '<path d="M2 15 L7 2 L12 10 L17 1 L22 9 L27 3 L31 15 Z"/></svg>')


def _karta_koncertu(data, k, pierwszy=False):
    """Jeden koncert: kiedy po lewej, co i gdzie po prawej.
    Najblizszy dostaje grzebien i mocniejsza kreske."""
    import html as _h
    e = lambda t: _h.escape(str(t or "").strip())
    if data:
        kiedy = ('<span class="konc-dzien">%d</span>'
                 '<span class="konc-mies">%s %d</span>' % (data.day, MIESIACE[data.month - 1], data.year))
        drobne = [DNI[data.weekday()]]
    else:
        kiedy = '<span class="konc-termin">%s</span>' % e(k.get("termin_opisowy") or "termin wkr\u00f3tce")
        drobne = []
    if k.get("godzina"):
        drobne.append("godz. " + e(k["godzina"]))
    if drobne:
        kiedy += '<span class="konc-tydz">%s</span>' % ", ".join(drobne)

    gdzie = " \u00b7 ".join([e(c) for c in (k.get("miejscowosc"), k.get("miejsce")) if (c or "").strip()])
    tytul = e(k.get("opis"))
    if k.get("link"):
        tytul = '<a href="%s" class="konc-link">%s</a>' % (e(k["link"]), tytul)
    cz = ['    <li class="konc%s"%s>' % (" konc-najblizszy" if pierwszy else "",
                                           ' data-data="%s"' % data.isoformat() if data else ' data-termin="1"'),
          '      <div class="konc-kiedy">%s%s</div>' % (GRZEBIEN if pierwszy else "", kiedy),
          '      <div class="konc-co">',
          '        <h3 class="konc-tytul">%s</h3>' % tytul]
    if gdzie:
        cz.append('        <p class="konc-gdzie">%s</p>' % gdzie)
    if k.get("wstep"):
        cz.append('        <p class="konc-wstep">%s</p>' % e(k["wstep"]))
    if k.get("bilety"):
        cz.append('        <p class="konc-bilety"><a href="%s" target="_blank" rel="noopener">Kup bilet</a></p>' % e(k["bilety"]))
    cz += ['      </div>', '    </li>']
    return "\n".join(cz)


def koncerty_html(d):
    """Najblizsze koncerty rosnaco, minione malejaco w rozwijanym bloku."""
    przyszle, minione = _koncerty_lista(d)
    cz = ['    <h3 class="aktual-date">Najbli\u017csze</h3>',
          '    <ol class="konc-lista" id="konc-przyszle">']
    if przyszle:
        cz += [_karta_koncertu(data, k, pierwszy=(n == 0)) for n, (data, k) in enumerate(przyszle)]
    cz.append('    </ol>')
    if not przyszle:
        cz.append('    <p class="konc-pusto" id="konc-pusto"><strong>Nowe terminy wkr\u00f3tce.</strong> '
                  'Najszybciej dowiesz si\u0119 o nich na '
                  '<a href="https://www.facebook.com/chorwydartychdomomkur">Facebooku</a> i '
                  '<a href="https://www.instagram.com/chorwydartychdomomkur/">Instagramie</a>.</p>')
    if minione:
        cz += ['    <details class="konc-minione">',
               '      <summary><span class="aktual-date">Za nami</span></summary>',
               '      <ol class="konc-lista" id="konc-minione">']
        cz += [_karta_koncertu(data, k) for data, k in minione]
        cz += ['      </ol>', '    </details>']
    return "\n".join(cz)


def pasek_koncert(d):
    """Pasek na pierwszym ekranie: pierwszy przyszly termin, albo nic."""
    import html as _h
    przyszle, _ = _koncerty_lista(d)
    if not przyszle:
        return ""
    data, k = przyszle[0]
    e = lambda t: _h.escape(str(t or "").strip())
    if data:
        kiedy = "%d %s" % (data.day, MIESIACE[data.month - 1])
        atr = ' data-data="%s"' % data.isoformat()
    else:
        kiedy = e(k.get("termin_opisowy") or "termin wkr\u00f3tce")
        atr = ' data-termin="1"'
    gdzie = ", ".join([e(c) for c in (k.get("miejscowosc"), k.get("miejsce")) if (c or "").strip()])
    return ('<a class="pasek-konc" id="pasek-konc" href="#aktualnosci"%s>'
            '<span class="pasek-etykieta">Najbli\u017cszy koncert</span>'
            '<span class="pasek-tresc"><b>%s</b>%s</span></a>'
            % (atr, kiedy, (" \u00b7 " + gdzie) if gdzie else ""))

def nagrania_html(d):
    cz = []
    for n, f in enumerate(d["filmy"]):
        cz.append('      <li><button type="button" class="pos-poz%s" data-yt="%s" data-tytul="%s" data-miejsce="%s"%s>'
                  '<span class="pos-poz-min"><img src="yt-%s.jpg" width="720" height="405" alt="" loading="lazy" decoding="async"%s></span>'
                  '<span class="pos-poz-txt"><b>%s</b><span>%s</span></span></button></li>'
                  % (" aktywny" if n == 0 else "", f.get("yt", ""),
                     f.get("tytul", ""), f.get("miejsce", ""),
                     ' aria-current="true"' if n == 0 else "", f.get("yt", ""),
                     mniejszy("yt-%s.jpg" % f.get("yt", ""), 400, "(min-width:900px) 132px, 30vw"),
                     f.get("tytul", ""), f.get("miejsce", "")))
    return "\n".join(cz)

def galeria_html(d):
    """Na start po dwa zdjecia z kazdego albumu; reszta po klknieciu przycisku."""
    cz, i, ukrytych = [], 0, 0
    for al in d["albumy"]:
        cz.append('  <div class="gl-rozdzial">')
        cz.append('    <div class="gl-etykieta"><h3>%s</h3><span>%s</span></div>' % (al["tytul"], al["podtytul"]))
        cz.append('    <div class="gl-siatka">')
        for nr, z in enumerate(al["zdjecia"]):
            dalsze = nr >= 2
            if dalsze:
                ukrytych += 1
            cz.append('      <figure class="gl-el%s"><button type="button" class="gl-btn" data-i="%d" data-duze="%s" '
                      'data-opis="%s" data-miejsce="%s" aria-label="Powiększ: %s"><img src="%s" width="%d" height="%d" '
                      'alt="%s" loading="lazy" decoding="async"%s><span class="gl-podpis">%s</span></button></figure>'
                      % (" gl-el-reszta" if dalsze else "",
                         i, sciezka(z.get("duzy") or z.get("maly")), z.get("opis", ""), z.get("miejsce", ""), z.get("opis", ""),
                         sciezka(z.get("maly") or z.get("duzy")), int(z.get("w") or 860), int(z.get("h") or 573),
                         z.get("alt") or z.get("opis", ""),
                         mniejszy(z.get("maly") or z.get("duzy"), 480, "(min-width:900px) 420px, 50vw"),
                         z.get("opis", "")))
            i += 1
        cz.append('    </div>')
        cz.append('  </div>')
        if al is not d["albumy"][-1]:
            cz.append('')
    if ukrytych:
        cz.append('')
        cz.append('  <button type="button" class="gl-wiecej" id="gl-wiecej">'
                  'Pokaż wszystkie zdjęcia <span>(jeszcze %d)</span></button>' % ukrytych)
    return "\n".join(cz)

def kalendarium_html(d):
    """Os czasu: rok, kropka i opis. Wyglad w CSS, nie w atrybutach."""
    import html as _h
    cz = []
    for n, w in enumerate(d["wpisy"]):
        ost = n == len(d["wpisy"]) - 1
        duza, wyr = w.get("duza_kropka", False), w.get("wyroznione", True)
        klasa_kropki = "kal-dot" + (" kal-dot-teraz" if duza else ("" if wyr else " kal-dot-cicha"))
        cz.append('    <div class="kal-item%s">' % ("" if not ost else " kal-item-ost"))
        cz.append('      <div class="kal-rok">%s</div>' % _h.escape(str(w.get("rok", ""))))
        cz.append('      <div class="%s"></div>' % klasa_kropki)
        cz.append('      <div class="kal-txt"><h3>%s</h3><p>%s</p></div>'
                  % (w.get("tytul", ""), w.get("opis", "")))
        cz.append('    </div>')
    return "\n".join(cz)

IKONY_REPERTUAR = {
    # rysowane ta sama kreska co grzebienie w kurniku: prosty ksztalt, bez cieni
    # pisanka: jajko z dwoma paskami — ludowe i kurze zarazem
    "pisanka":  "M16 2.5 C22 2.5 27 10.5 27 18 C27 24.3 22 29.5 16 29.5 C10 29.5 5 24.3 5 18 "
                "C5 10.5 10 2.5 16 2.5 Z M6.2 14.5 L25.8 14.5 M5.3 20.5 L26.7 20.5",
    "nuta":     "M13 24 a4 3.4 0 1 0 0.2 -0.2 Z M17 23 L17 7 L27 4 L27 19",
    "scena":    "M16 3 L19.6 12 L29 12 L21.4 17.6 L24.4 27 L16 21.4 L7.6 27 L10.6 17.6 L3 12 L12.4 12 Z",
    "gwiazda":  "M16 2 L18.4 11.6 L28 14 L18.4 16.4 L16 30 L13.6 16.4 L4 14 L13.6 11.6 Z",
    "fala":     "M2 16 L7 7 L11 22 L16 5 L21 24 L25 10 L30 16",
    "choragiew":"M8 29 L8 3 M8 4 L27 8 L8 14 Z",
}
IKONY_PELNE = ("scena", "gwiazda", "choragiew")      # rysunki wypelnione kolorem


def _ikona_repertuaru(nazwa):
    """Znak nurtu: prosty rysunek, kolor bierze sie ze stylu."""
    sciezka_d = IKONY_REPERTUAR.get(nazwa)
    if not sciezka_d:
        return ""
    pelna = " rep-ikona-pelna" if nazwa in IKONY_PELNE else ""
    return ('<svg class="rep-ikona%s" viewBox="0 0 32 32" aria-hidden="true">'
            '<path d="%s"/></svg>' % (pelna, sciezka_d))


def repertuar_html(d):
    """Karty nurtow repertuaru, kazda z wlasnym znakiem."""
    domyslne = ("pisanka", "nuta", "scena", "gwiazda", "fala", "choragiew")
    cz = []
    for n, k in enumerate(d["karty"]):
        ikona = (k.get("ikona") or "").strip() or (domyslne[n] if n < len(domyslne) else "kwiat")
        cz.append('    <div class="rep-item"><div class="rep-nr">%s</div><h3 class="rep-name">%s</h3>'
                  '<div class="rep-desc">%s</div></div>'
                  % (_ikona_repertuaru(ikona), k.get("nazwa", ""), k.get("opis", "")))
    return "\n".join(cz)

def nowiny_html(d):
    cz = []
    for w in d.get("wpisy", []):
        yt = (w.get("yt") or "").strip()
        klasa = "now-wpis" + ("" if (w.get("foto") or yt) else " now-sam-tekst") + (" now-pion" if yt else "")
        cz.append('  <article class="%s">' % klasa)
        if yt:
            mini = (w.get("klatka") or "").strip()
            zrodlo = (sciezka(mini) if mini
                      else "https://i.ytimg.com/vi/%s/oardefault.jpg" % yt)
            cz.append('    <div class="now-foto now-film"><button type="button" class="now-play" data-yt="%s" '
                      'aria-label="Odtwórz zapowiedź: %s">'
                      '<img src="%s" alt="" width="1080" height="1920" loading="lazy" decoding="async"%s>'
                      '<span class="pos-play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span>'
                      '</button></div>'
                      % (yt, w.get("tytul", ""), zrodlo,
                         mniejszy(mini, 540, "(min-width:900px) 259px, 60vw") if mini else ""))
        elif w.get("foto"):
            cz.append('    <div class="now-foto"><button type="button" class="gl-btn now-lupa" '
                      'data-duze="%s" data-opis="%s" data-miejsce="%s" aria-label="Powiększ zdjęcie: %s">'
                      '<img src="%s" alt="%s" width="1400" height="787" loading="lazy" decoding="async"%s>'
                      '</button></div>'
                      % (sciezka(w["foto"]), w.get("tytul", ""), w.get("data", ""), w.get("tytul", ""),
                         sciezka(w["foto"]), w.get("foto_alt", ""),
                         mniejszy(w["foto"], 800, "(min-width:900px) 620px, 100vw")))
        cz.append('    <div class="now-txt">')
        cz.append('      <p class="now-data">%s</p>' % w.get("data", ""))
        cz.append('      <h3 class="now-tytul">%s</h3>' % w.get("tytul", ""))
        cz.append('      <div class="body-txt">%s</div>' % w.get("tekst", ""))
        cz.append('    </div>')
        cz.append('  </article>')
    return "\n".join(cz)


def dane_strukturalne(koncerty, strona):
    """Dane dla wyszukiwarek: zespol i jego przyszle koncerty (schema.org)."""
    import datetime, json as _json
    dzis = datetime.date.today()
    adres = {"@type": "PostalAddress", "addressLocality": "Brwinów",
             "addressRegion": "mazowieckie", "addressCountry": "PL"}
    zespol = {
        "@context": "https://schema.org", "@type": "MusicGroup",
        "@id": "https://chwdk.netlify.app/#zespol",
        "name": "Chór Wydartych Domom Kur", "alternateName": "ChWDK",
        "foundingDate": "2013", "foundingLocation": {"@type": "Place", "name": "Brwinów"},
        "genre": ["Muzyka chóralna", "Muzyka ludowa", "Kolędy"],
        "url": "https://chwdk.netlify.app/",
        "logo": "https://chwdk.netlify.app/a72d95bbba.png",
        "image": "https://chwdk.netlify.app/og.jpg",
        "description": strona.get("meta_opis", ""),
        "address": adres,
        "sameAs": ["https://www.youtube.com/@chorwydartychdomomkur6706",
                   "https://www.instagram.com/chorkur/",
                   "https://www.facebook.com/CHWDK.chorwydartychdomomkur/"],
    }
    wydarzenia = []
    przyszle, _ = _koncerty_lista(koncerty)
    for data, k in przyszle:
        if not data:
            continue                      # termin bez dokladnej daty pomijamy
        nazwa = (k.get("opis") or "").strip() or "Koncert ChWDK"
        miasto = (k.get("miejscowosc") or "").strip() or "Brwin\u00f3w"
        miejsce = (k.get("miejsce") or "").strip() or miasto
        start = data.isoformat()
        if (k.get("godzina") or "").strip():
            godz = k["godzina"].split("\u2013")[0].split("-")[0].strip().replace(".", ":")
            if godz.count(":") == 1:
                start += "T" + godz
        wyd = {
            "@context": "https://schema.org", "@type": "MusicEvent",
            "name": nazwa, "startDate": start,
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": {"@type": "Place", "name": miejsce,
                         "address": dict(adres, addressLocality=miasto)},
            "performer": {"@id": "https://chwdk.netlify.app/#zespol"},
            "organizer": {"@id": "https://chwdk.netlify.app/#zespol"},
            "image": "https://chwdk.netlify.app/og.jpg",
        }
        if (k.get("link") or "").strip():
            wyd["url"] = k["link"].strip()
        if "wolny" in (k.get("wstep") or "").lower():
            wyd["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "PLN",
                             "availability": "https://schema.org/InStock"}
        wydarzenia.append(wyd)
    kawalki = ['<script type="application/ld+json">%s</script>' % _json.dumps(zespol, ensure_ascii=False)]
    for w in wydarzenia:
        kawalki.append('<script type="application/ld+json">%s</script>' % _json.dumps(w, ensure_ascii=False))
    return "\n".join(kawalki)


def warianty_zdjecia(plik, szerokosci=(480, 800, 1200), katalog="."):
    """Zwraca atrybut srcset, jesli obok pliku leza mniejsze wersje (nazwa-480.jpg itd.).
    Dzieki temu telefon pobiera mniejsze zdjecie. Gdy wersji nie ma, zwraca pusty tekst,
    wiec podmiana zdjecia w panelu niczego nie psuje."""
    import os
    if not plik or "." not in plik:
        return "", ""
    rdzen, roz = plik.rsplit(".", 1)
    czesci, maks = [], None
    for w in szerokosci:
        nazwa = "%s-%d.%s" % (rdzen, w, roz)
        if os.path.exists(os.path.join(katalog, nazwa)):
            czesci.append("%s %dw" % (nazwa, w))
    if not czesci:
        return "", ""
    szer_oryginalu = szerokosc_pliku(os.path.join(katalog, plik))
    if szer_oryginalu:
        czesci.append("%s %dw" % (plik, szer_oryginalu))
    srcset = ", ".join(czesci)
    return (' srcset="%s" sizes="100vw"' % srcset), srcset


def szerokosc_pliku(sciezka):
    """Odczytuje szerokosc zdjecia JPEG lub PNG wprost z pliku."""
    try:
        with open(sciezka, "rb") as f:
            glowa = f.read(2)
            if glowa == b"\x89P":                      # PNG
                f.seek(16)
                import struct
                return struct.unpack(">I", f.read(4))[0]
            if glowa != b"\xff\xd8":                   # nie JPEG
                return None
            while True:                                 # JPEG: szukamy naglowka ramki
                b1 = f.read(1)
                if not b1: return None
                if b1 != b"\xff": continue
                znacznik = f.read(1)
                while znacznik == b"\xff": znacznik = f.read(1)
                if not znacznik: return None
                n = znacznik[0]
                if 0xC0 <= n <= 0xCF and n not in (0xC4, 0xC8, 0xCC):
                    f.read(3)
                    import struct
                    struct.unpack(">H", f.read(2))[0]   # wysokosc
                    return struct.unpack(">H", f.read(2))[0]
                import struct
                dl = struct.unpack(">H", f.read(2))[0]
                f.seek(dl - 2, 1)
    except (OSError, struct.error):
        return None


def strona_en(en, foto_hero):
    """Tresc podstrony angielskiej: tekst o chorze, fakty i zaproszenie do wspolpracy."""
    fakty = [
        ("2024", "Participant · <em>Warsaw Autumn</em> international festival"),
        ("2020", "Concert · Church of the Assumption of the Virgin Mary, Vilnius"),
        ("2016", "Silver Award · National Carol Competition, Chełmno"),
        ("", "Bronze Awards · Rzeszów &amp; Goniądz, plus a special award"),
    ]
    wiersze = "\n".join(
        '        <div class="pod-fakt"><b>%s</b><span>%s</span></div>' % (rok, opis)
        for rok, opis in fakty)
    foto = str(foto_hero or "").lstrip("/")
    obraz = ('    <img class="pod-foto" src="/%s" width="1600" height="1200" loading="lazy" decoding="async"\n'
             '         alt="A dozen singers in white shirts and red coral necklaces pose in a bright room">\n' % foto) if foto else ""
    return (
        '  <p class="eyebrow">%s</p>\n'
        '  <h1>ChWDK in <em>English</em></h1>\n'
        '%s'
        '  <div class="pod-grid">\n'
        '    <div class="body-txt">%s</div>\n'
        '    <div>\n'
        '      <div>\n%s\n      </div>\n'
        '      <div class="pod-cta">\n'
        '        <p class="lead">%s</p>\n'
        '        <p class="sub">%s</p>\n'
        '        <a href="/#kontakt" class="btn-fill">%s</a>\n'
        '      </div>\n'
        '    </div>\n'
        '  </div>\n'
        % (en.get("en_eyebrow", ""), obraz, en.get("en_tekst", ""), wiersze,
           en.get("en_cta_tytul", ""), en.get("en_cta_opis", ""), en.get("en_cta_btn", "")))


def strona_404():
    """Polska strona dla adresu, ktorego nie ma."""
    return ('  <div class="pod-srodek">\n'
            '    <img src="/a72d95bbba.png" alt="" width="180" height="163">\n'
            '    <h1>Ta kura uciekła <em>z grzędy</em></h1>\n'
            '    <p>Strony, której szukasz, tu nie ma. Może zmieniła adres, a może nigdy jej nie było.</p>\n'
            '    <a href="/" class="btn-fill">Wróć na stronę główną</a>\n'
            '  </div>\n')
