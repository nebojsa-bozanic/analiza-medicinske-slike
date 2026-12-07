# Analiza medicinske slike — sajt predmeta

Sajt master predmeta *Analiza medicinske slike* (FTN Novi Sad), koji izvode [prof. dr Vladimir Petrović](https://www.ktios.ftn.uns.ac.rs/profesori/vladimir-petrovic/) i [dr Nebojša Božanić](https://www.ktios.ftn.uns.ac.rs/asistenti/nebojsa-bozanic/). Napravljen je u [Quarto](https://quarto.org)-u.

## Struktura

```
_quarto.yml            podešavanja sajta i navigacija podstrana
_raspored.yml          raspored po nedeljama (jedan izvor za početnu i stranu Raspored)
index.qmd              početna: SR/EN tekst, hero i meni u zaglavlju fajla
raspored.qmd           raspored i kontrolne tačke
moduli/                šest modula (M1–M6) i pregled
predavanja/            predavanja; metodoloski-minimum.qmd su revealjs slajdovi
vezbe/                 opis dve vežbe (notebook-e dodajte ovde)
projekti/              pregled projekata, mapa koncepata, PDF sa temama
materijali/ams24/      stara predavanja (pptx) iz 2024.
_layout/               izgled početne (Bulma šablon, CSS, JS, Lua filter) i CSS podstrana
.github/workflows/     automatska objava na GitHub Pages
```

## Početna strana

Početna ima poseban izgled (Bulma, prekidač SR/EN, tamna tema). Ostale strane koriste standardni Quarto izgled.

- **Tekst** se piše u `index.qmd`. Kratak dvojezični tekst: `[Kontakt]{.sr}[Contact]{.en}`. Pasusi, liste i tabele: blok `::: sr … :::`, odmah zatim blok `::: en … :::`.
- **Nova sekcija:** `## [Naslov]{.sr}[Title]{.en} {#id}`. Raspored sekcije se bira klasom: bez klase (kratak tekst, npr. Kontakt), `.full` (liste i tabele), `.centered` (Opis predmeta) ili `.wide` (Literatura).
- **Meni, dugmad i autori** su u zaglavlju `index.qmd` (`course:`). Meni podstrana je u `_quarto.yml`. Kad dodaš stranu, dodaj je na oba mesta.

## Dvojezičnost (SR/EN)

Ceo sajt ima prekidač SR/EN. Izbor se pamti u pregledaču i važi na svim stranama.

- Na svakoj strani je sadržaj napisan kao par blokova: `::: sr … :::`, pa odmah `::: en … :::`. Filter `_layout/ams.lua` ih spaja pasus po pasus. Zato strana mora u zaglavlju da ima `filters: [../_layout/ams.lua]` (za strane u korenu: `_layout/ams.lua`).
- Naslovi: `## [Teme]{.sr}[Topics]{.en} {#teme}`. Id (`#teme`) piši ručno, da bi linkovi radili u oba jezika.
- Naslov strane: `title: "[Vežbe]{.sr}[Labs]{.en}"` i `pagetitle: "Vežbe · Labs"` (za karticu pregledača).
- Meni podstrana (`_quarto.yml`) koristi isti zapis `[…]{.sr}[…]{.en}`.
- Slajdovi (metodološki minimum, pptx) i PDF sa projektima su samo na srpskom. Na engleskoj verziji to piše uz link.

## Raspored

Raspored se menja samo u `_raspored.yml`. Iz njega se prave tabela na početnoj (SR/EN) i tabela na strani Raspored (SR). `highlight: test` boji red žuto, a `highlight: session` plavo (samo na početnoj).

## Za dopunu

Mesta koja treba dopuniti označena su blokom `::: {.dopuna}` (na sajtu se vide kao narandžasti okviri). Pretraga: `grep -rn "dopuna" --include=*.qmd .`

## Lokalno

```bash
quarto preview      # pregled uz automatsko osvežavanje
quarto render       # gradi sajt u _site/
```

## Objava na GitHub Pages

Svaki push na `main` pokreće `.github/workflows/publish.yml`, koji renderuje sajt i objavljuje ga. Potrebno je samo jednom podesiti: *Settings → Pages → Source: GitHub Actions*.
