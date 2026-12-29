# Analiza medicinske slike — sajt predmeta

Sajt master predmeta *Analiza medicinske slike* (FTN Novi Sad), koji izvode [prof. dr Vladimir Petrović](https://www.ktios.ftn.uns.ac.rs/profesori/vladimir-petrovic/) i [dr Nebojša Božanić](https://www.ktios.ftn.uns.ac.rs/asistenti/nebojsa-bozanic/). Napravljen je u [Quarto](https://quarto.org)-u.

## Struktura

```
_quarto.yml            podešavanja sajta i navigacija podstrana
_raspored.yml          raspored po nedeljama (jedan izvor za početnu i Plan nastave)
index.qmd              početna: SR/EN tekst, hero i meni u zaglavlju fajla
moduli/                pet modula (M1–M5) i mapa predmeta
predavanja/            predavanja, svako kao strana i kao slajdovi
vezbe/                 opis četiri vežbe (notebook-i se ne objavljuju)
projekti/              teme, lista za praćenje i pravila
_layout/               izgled početne (Bulma šablon, CSS, JS, Lua filter) i CSS podstrana
.github/workflows/     automatska objava na GitHub Pages
```

## Početna strana

Početna ima poseban izgled (Bulma, prekidač SR/EN, tamna tema). Ostale strane koriste standardni Quarto izgled.

- **Tekst** se piše u `index.qmd`. Kratak dvojezični tekst: `[Kontakt]{.sr}[Contact]{.en}`. Pasusi, liste i tabele: blok `::: sr … :::`, odmah zatim blok `::: en … :::`.
- **Nova sekcija:** `## [Naslov]{.sr}[Title]{.en} {#id}`. Raspored sekcije se bira klasom: bez klase (kratak tekst, npr. Kontakt), `.full` (liste i tabele), `.centered` (Opis predmeta) ili `.wide` (široke tabele).
- **Meni, dugmad i autori** su u zaglavlju `index.qmd` (`course:`). Meni podstrana je u `_quarto.yml`. Kad dodaš stranu, dodaj je na oba mesta.

## Dvojezičnost (SR/EN)

Ceo sajt ima prekidač SR/EN. Izbor se pamti u pregledaču i važi na svim stranama.

- Na svakoj strani je sadržaj napisan kao par blokova: `::: sr … :::`, pa odmah `::: en … :::`. Filter `_layout/ams.lua` ih spaja pasus po pasus. Zato strana mora u zaglavlju da ima `filters: [../_layout/ams.lua]` (za strane u korenu: `_layout/ams.lua`).
- Naslovi: `## [Teme]{.sr}[Topics]{.en} {#teme}`. Id (`#teme`) piši ručno, da bi linkovi radili u oba jezika.
- Naslov strane: `title: "[Vežbe]{.sr}[Labs]{.en}"` i `pagetitle: "Vežbe · Labs"` (za karticu pregledača).
- Meni podstrana (`_quarto.yml`) koristi isti zapis `[…]{.sr}[…]{.en}`.

## Raspored

Raspored se menja samo u `_raspored.yml`. Iz njega se prave tabela na početnoj i tabela u Planu nastave (obe SR/EN). `highlight: test` boji red žuto, a `highlight: session` plavo (samo na početnoj).

## Za dopunu

Mesta koja treba dopuniti označena su blokom `::: {.dopuna}` (na sajtu se vide kao narandžasti okviri). Pretraga: `grep -rn "dopuna" --include=*.qmd .`

## Provera znanja (kviz)

Provera znanja (kviz) ima svoju stranu za svaki modul, `moduli/kviz-m1.qmd` … `kviz-m5.qmd`, i zbirnu stranu `moduli/kviz.qmd`; na strani modula je samo dugme. Pitanja su u `moduli/_kviz/m1.qmd` … `m5.qmd` (fascikla sa `_` se ne objavljuje kao zasebna strana), a strana kviza ih uključuje sa `{{< include _kviz/m3.qmd >}}`. Prikaz pitanja jedno po jedno, proveru i rezultat radi `_layout/kviz.js`; ništa se ne čuva i ne šalje.

Svako pitanje je blok `::: {.kviz tip="…"}` sa uobičajenim parom `::: sr` / `::: en`:

- `tip="izbor" tacno="2"`: prva lista su ponuđeni odgovori, `tacno` je redni broj tačnog (od 1); na strani se prikazuju izmešanim redom;
- `tip="racun" parametri="se=80:98:1; L=80|400|4096" odgovor="formula" tolerancija="0.5" (ili relativna, npr. "1%") decimale="1" jedinica="%"`: u tekstu `{se}` postaje nasumična vrednost (`min:max:korak` ili lista `a|b|c`), a `odgovor` je JavaScript izraz (`Math.log10` i sl.);
- `tip="otvoreno"`: odgovor se otkriva klikom.

Objašnjenje ide u blok `::: objasnjenje` (za otvorena pitanja `::: odgovor`) i treba da se završi linkom na slajd.

## Napomene predavača

Napomene uz predavanja (šta popraviti, ideje za sledeću godinu) čuvaju se samo lokalno, u fascikli `_napomene/`, koja je u `.gitignore`: nisu ni u repozitorijumu ni na sajtu. Filter `_layout/ams.lua` uz to briše svaki blok `::: notes` iz predavanja pre objave.

## Lokalno

```bash
quarto preview      # pregled uz automatsko osvežavanje
quarto render       # gradi sajt u _site/
```

## Objava na GitHub Pages

Svaki push na `main` pokreće `.github/workflows/publish.yml`, koji renderuje sajt i objavljuje ga. Potrebno je samo jednom podesiti: *Settings → Pages → Source: GitHub Actions*.
