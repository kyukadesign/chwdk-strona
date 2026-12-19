# -*- coding: utf-8 -*-
"""Składa index.html z szablon.html + plików tresc/*.json."""
import json, os, re, sys
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
import bloki
def wczytaj(n): return json.load(open(os.path.join(SP, "tresc-" + n), encoding="utf-8"))
import glob
teksty = {}
for sciezka in sorted(glob.glob(os.path.join(SP, "tresc-*.json"))):
    nazwa = os.path.basename(sciezka)
    if nazwa in ("tresc-chor.json", "tresc-kadry-glow.json", "tresc-koncerty.json", "tresc-nagrania.json",
                 "tresc-galeria.json", "tresc-kalendarium.json", "tresc-repertuar.json", "tresc-nowiny.json"):
        continue
    teksty.update(json.load(open(sciezka, encoding="utf-8")))
chor = wczytaj("chor.json")
teksty.update({k: v for k, v in wczytaj("koncerty.json").items() if k.startswith("foto_")})
teksty["stopka"] = wczytaj("koncerty.json").get("stopka", "")
teksty["galeria_lead"] = wczytaj("galeria.json").get("lead", "")
teksty["nagrania_lead"] = wczytaj("nagrania.json").get("lead", "")
teksty["nagrania_kanal"] = wczytaj("nagrania.json").get("kanal", "")
teksty["nagrania_ile"] = str(len(wczytaj("nagrania.json").get("filmy", [])))
# zdjecia w tresci: telefon ma pobierac mniejsza wersje
teksty["scena_srcset"] = bloki.mniejszy(teksty.get("foto_scena", ""), 480,
                                        "(min-width:900px) 520px, 100vw")
teksty["onas_srcset"] = bloki.mniejszy(teksty.get("foto_o_nas", ""), 480,
                                       "(min-width:900px) 520px, 100vw")
# nadpisy nad tytulami: akapit powstaje tylko wtedy, gdy tekst jest wpisany
def _nadpis(t):
    t = str(t or "").strip()
    return ('<p class="eyebrow">%s</p>' % t) if t else ""
teksty["dolacz_nadpis"] = _nadpis(teksty.get("dolacz_eyebrow"))
teksty["form_nadpis"] = _nadpis(teksty.get("form_eyebrow"))
teksty["repertuar_nadpis"] = _nadpis(wczytaj("repertuar.json").get("eyebrow"))
teksty["historia_nadpis"] = _nadpis(wczytaj("kalendarium.json").get("eyebrow"))
teksty.update({"nowiny_eyebrow": wczytaj("nowiny.json").get("eyebrow",""), "nowiny_tytul": wczytaj("nowiny.json").get("tytul","")})
_hero = str(teksty.get("foto_hero", "")).lstrip("/")
_atrybut, _lista = bloki.warianty_zdjecia(_hero, katalog=SP)
teksty["hero_srcset"] = _atrybut
_dyr = str(teksty.get("foto_dyrygentki", "")).lstrip("/")
_a2, _l2 = bloki.warianty_zdjecia(_dyr, szerokosci=(480, 800), katalog=SP)
teksty["dyr_srcset"] = _a2.replace('sizes="100vw"', 'sizes="(min-width:900px) 600px, 100vw"')
teksty["hero_preload_srcset"] = (' imagesrcset="%s" imagesizes="100vw"' % _lista) if _lista else ""
chor["kadry_glow"] = wczytaj("kadry-glow.json")          # dane techniczne, poza CMS
s = open(os.path.join(SP, "szablon.html"), encoding="utf-8").read()
c, dyr, glowy = bloki.chor_js(chor)
blok = {"CHOR": c, "DYR": dyr, "GLOWY": glowy,
        "KONCERTY": bloki.koncerty_html(wczytaj("koncerty.json")),
        "PASEK_KONCERT": bloki.pasek_koncert(wczytaj("koncerty.json")),
        "NAGRANIA": bloki.nagrania_html(wczytaj("nagrania.json")),
        "GALERIA": bloki.galeria_html(wczytaj("galeria.json")),
        "KALENDARIUM": bloki.kalendarium_html(wczytaj("kalendarium.json")),
        "REPERTUAR": bloki.repertuar_html(wczytaj("repertuar.json")),
        "NOWINY": bloki.nowiny_html(wczytaj("nowiny.json")),
        "DANE_STRUKTURALNE": bloki.dane_strukturalne(wczytaj("koncerty.json"), wczytaj("strona.json"))}
for k, v in blok.items(): s = s.replace("{{%s}}" % k, v)
for k, v in teksty.items():
    if k.startswith("foto_"): v = str(v).lstrip("/")      # CMS zapisuje /plik.jpg
    s = s.replace("{{%s}}" % k, v)
puste = re.findall(r'\{\{([A-Za-z_]+)\}\}', s)
if puste: sys.exit("BŁĄD: niewypełnione znaczniki: %s" % sorted(set(puste)))
wyjscie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SP, "index.html")
open(wyjscie, "w", encoding="utf-8").write(s)
print("zapisano %s (%d B)" % (wyjscie, len(s)))

# ---------- podstrony: /en/ i 404 ----------
if len(sys.argv) <= 1:                                   # tylko przy zwyklej budowie
    fonty = "\n".join(re.findall(r"@font-face\{[^}]*\}", s))
    fonty = re.sub(r"url\((?!/)", "url(/", fonty)        # podstrona lezy glebiej, wiec sciezki od korzenia
    szkielet = open(os.path.join(SP, "szablon-podstrona.html"), encoding="utf-8").read()

    def zapisz_podstrone(gdzie, pola, tresc):
        p = szkielet.replace("{{FONTY}}", fonty).replace("{{POD_TRESC}}", tresc)
        for k, v in pola.items():
            p = p.replace("{{%s}}" % k, v)
        brak = re.findall(r"\{\{([A-Za-z_]+)\}\}", p)
        if brak:
            sys.exit("BŁĄD w %s: niewypełnione znaczniki: %s" % (gdzie, sorted(set(brak))))
        katalog = os.path.dirname(os.path.join(SP, gdzie))
        if katalog and not os.path.isdir(katalog):
            os.makedirs(katalog)
        open(os.path.join(SP, gdzie), "w", encoding="utf-8").write(p)
        print("zapisano %s (%d B)" % (gdzie, len(p)))

    en = wczytaj("english.json")
    zapisz_podstrone("en/index.html", {
        "lang": "en",
        "pod_tytul": "Chór Wydartych Domom Kur — a women\u2019s choir from Brwinów, Poland",
        "pod_opis": ("A women\u2019s choir founded in 2013 in Brwinów near Warsaw. Folk songs, "
                     "pre-war Warsaw tunes, carols and contemporary music. Open to invitations "
                     "and joint projects."),
        "pod_head": ('<link rel="canonical" href="https://chwdk.netlify.app/en/">\n'
                     '<link rel="alternate" hreflang="pl" href="https://chwdk.netlify.app/">\n'
                     '<link rel="alternate" hreflang="en" href="https://chwdk.netlify.app/en/">\n'
                     '<link rel="alternate" hreflang="x-default" href="https://chwdk.netlify.app/">'),
        "pod_nav_label": "Main",
        "pod_logo_href": "/en/",
        "pod_wroc_href": "/",
        "pod_wroc_lang": "pl",
        "pod_wroc": "Polski",
    }, bloki.strona_en(en, teksty.get("foto_hero", "")))

    zapisz_podstrone("404.html", {
        "lang": "pl",
        "pod_tytul": "Nie ma takiej strony — Chór Wydartych Domom Kur",
        "pod_opis": "Strony, której szukasz, nie ma pod tym adresem.",
        "pod_head": '<meta name="robots" content="noindex">',
        "pod_nav_label": "Główne",
        "pod_logo_href": "/",
        "pod_wroc_href": "/",
        "pod_wroc_lang": "pl",
        "pod_wroc": "Strona główna",
    }, bloki.strona_404())
