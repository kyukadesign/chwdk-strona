# Jak edytować stronę ChWDK

Strona składa się z dwóch rzeczy: **treści** (teksty, koncerty, zdjęcia w galerii)
i **wyglądu** (układ, kolory, odstępy). Edytuje się je w innych miejscach.

Adres strony: **chwdk.netlify.app**

---

## Treść — w panelu

Wejdź na **app.pagescms.org** i zaloguj się przez **GitHub**.

> Trzeba wybrać GitHub. Po zalogowaniu przez Google albo mailem panel nie widzi
> repozytorium i pokazuje „No projects yet".

Po zalogowaniu wybierz **chwdk-strona**. W środku są wszystkie teksty, poukładane
w sekcje:

| Sekcja w panelu | Co zmienia |
|---|---|
| Kalendarz koncertów | daty i miejsca występów, dopisek pod listą |
| Skład chóru | chórzystki i ich głosy, tekst o dyrygentce |
| Galeria zdjęć | albumy i podpisy pod zdjęciami |
| Nagrania (YouTube) | filmy, opis, adres kanału |
| Aktualności | wpisy „Co u nas" — tekst, data, film lub zdjęcie |
| Historia (oś czasu) | wpisy w kalendarium |
| Repertuar | karty z rodzajami muzyki |
| Strona główna i stopka | hasło w nagłówku, dane w stopce |
| O nas, Zespół, Dyrygentka | teksty wstępne w tych sekcjach |
| Wersja angielska | sekcja „ChWDK in English" |
| Formularz kontaktowy | etykiety pól i teksty formularza |

Zmieniasz, klikasz **Save**. Strona aktualizuje się sama, zwykle w kilkanaście sekund.

---

## Wygląd — plik `szablon.html`

Układ, kolory, odstępy, czcionki i skrypty są w `szablon.html` — tu edytuje się
normalnie, przez GitHuba (ikona ołówka przy pliku albo klawisz `.`).

Sekcje są opisane komentarzami, więc szuka się ich przez Ctrl/Cmd+F:
`HERO`, `MANIFEST`, `GRZĘDA` (kurnik), `DYRYGENTKA`, `POSŁUCHAJ NAS`,
`AKTUALNOŚCI` (kalendarz), `O NAS`, `KALENDARIUM`, `GALERIA`, `REPERTUAR`,
`ENGLISH`, `FORMULARZ`.

W miejscach, gdzie wchodzi treść z panelu, stoją znaczniki w podwójnych
nawiasach klamrowych, np. `{{onas_tekst}}`. Nie usuwaj ich — bez nich strona
się nie zbuduje.

---

## Czego nie ruszać: `index.html`

**`index.html` składa się automatycznie.** Po każdej zmianie treści albo szablonu
automat (GitHub Actions) buduje ten plik od nowa i zapisuje jako „Automat ChWDK".

Dlatego ręczna poprawka w `index.html` zniknie przy najbliższym zapisie z panelu.
Jeśli coś trzeba zmienić — zmień to w panelu albo w `szablon.html`.

---

## Zdjęcia

Pliki leżą luzem w głównym folderze repozytorium (bez podfolderów — Safari nie
potrafi ich wgrywać). Nowe wgrywa się przez **Add file → Upload files**.

Zdjęcia do galerii idą parami: mniejsze do miniatury (szerokość ok. 860 px)
i większe do powiększenia (ok. 1800 px), nazwane tak samo, z `-d` na końcu nazwy
tej większej.

Portrety chórzystek w kurniku są wycinane ręcznie (319×380 px) i dopisywane
w pliku `tresc-kadry-glow.json` — tego celowo nie ma w panelu.

---

## Jak cofnąć zmianę

Netlify → **Deploys** → wybierz wcześniejszą wersję → **Publish deploy**.
Strona wraca natychmiast, a poprawkę można zrobić na spokojnie.

Przy większej zmianie w `szablon.html` warto przy zapisie wybrać
*Create a new branch and start a pull request* — Netlify zrobi wtedy podgląd pod
osobnym adresem i można obejrzeć efekt przed wrzuceniem na stronę.

Po każdej zmianie warto zerknąć na stronę także na telefonie.
