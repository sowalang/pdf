# sopdf

Biblioteka w języku [Sowa](https://github.com/sowalang/sowa): robi pliki PDF, np. faktury, umowy i raporty. Jest napisana w całości w Sowie i nie używa żadnego innego programu ani biblioteki.

**Wersje 0.x są próbne.** Funkcje i typy mogą się zmienić w każdej wersji.

```sh
sowa add https://github.com/sowalang/sopdf
```

```
fn summary() -> sopdf.Document
  rows = [["Projekt strony", "4 920,00 zł"], ["Hosting", "738,00 zł"]]
  return sopdf.document("Rozliczenie 1/2027", "pl", [
    sopdf.heading("Rozliczenie 1/2027"),
    sopdf.paragraph("Dziękujemy za współpracę."),
    sopdf.table([sopdf.column("Usługa"), sopdf.numbers("Kwota")], rows) with totals: [["Razem", "5 658,00 zł"]],
    sopdf.link("Zapłać w internecie", "https://example.com/zaplac"),
  ])
```

`sopdf.render(summary())` zwraca gotowy plik jako `Bytes` albo `sopdf.RenderError`. Zapisuje go już program, np. przez `files.write_bytes`.

Wszystko, co biblioteka udostępnia, stoi w [src/sopdf.sowa](src/sopdf.sowa). Kod jest w [impl/](impl/).

## Co umie

- **Bloki zamiast współrzędnych.** Nagłówki, akapity, kolumny, tabele, obrazy, odsyłacze, linie, odstępy i nowe strony układają się same. Nagłówek tabeli powtarza się na każdej stronie, a tytuł rozdziału nie zostaje sam na dole.
- **Polskie znaki od razu.** Wbudowany Noto Sans ma łacinę, grekę, cyrylicę, znaki walut i kilkadziesiąt symboli. Do pliku trafiają tylko użyte znaki. Własny font TrueType podaje się w `OwnFonts`.
- **Łamanie wierszy po polsku.** „i”, „w” i „z” nie zostają na końcu wiersza, a „1 234,50” się nie dzieli.
- **Obrazy PNG i JPEG**, także z przezroczystością i zdjęcia obrócone przez telefon.
- **Archiwum i dostępność.** Każdy plik jest zgodny z PDF/A-2a i PDF/UA-1: ma znaczniki dla czytników ekranu, język, zakładki i wszystkie fonty w środku.
- **Ten sam dokument daje zawsze ten sam plik**, co do bajtu.

## Bezpieczeństwo

- Biblioteka ma same czyste funkcje. Nie czyta plików i nie łączy się z siecią.
- Tekst od użytkownika nie może nic dopisać do pliku, bo jest zapisany jako numery znaków.
- W pliku nie ma skryptów, formularzy ani załączników. Odsyłacz może prowadzić tylko do `https://` i `mailto:`.
- Uszkodzony obraz albo font to zwykły błąd, a nie awaria programu. Obraz może mieć najwyżej 30 000 punktów w boku i 25 milionów razem, więc mały plik nie zajmie całej pamięci.
- Z JPEG znikają dane o zdjęciu, np. miejsce, w którym je zrobiono.
- Długość dokumentu nie ma granicy. Jeśli treść przychodzi z internetu, ogranicz ją w swoim programie.

## Co warto wiedzieć

- Gdy tekst wpisuje użytkownik, może w nim być znak, którego nie ma w foncie, np. emoji. `render` zwraca wtedy `MissingCharacter`, a `printable` zamienia takie znaki na „?”.
- Tabela na 10 000 wierszy powstaje w 0,2 s, a na 100 000 wierszy w 2 s i zajmuje 600 MB pamięci (Apple Silicon).

## Czego nie ma

- szyfrowania i podpisu elektronicznego,
- pism pisanych od prawej i łączonych, np. arabskiego i hindi, oraz chińskiego i japońskiego w foncie wbudowanym,
- różnych krojów w jednym akapicie,
- formularzy do wypełnienia,
- daty utworzenia w pliku,
- JPEG w CMYK i PNG z przeplotem,
- czytania i zmieniania gotowych plików PDF.

## Zmiany w bibliotece

```sh
sowa check
sowa test
sowa review --base main
```

Wynik tych poleceń wklej do opisu PR. Resztę opisu, czyli co ma przejrzeć człowiek, tłumaczy [Opis PR w Sowie](https://github.com/sowalang/sowa/blob/main/docs/pull-requests.md).

Wersja to tag `vX.Y.Z`. Wydanego tagu się nie przesuwa: programy mają w `sowa.toml` hash plików i odrzucą inną treść. Poprawka to zawsze nowa wersja.

## Licencja

[MIT](LICENSE). Wbudowany font Noto Sans ma licencję [SIL OFL 1.1](fonts/OFL.txt).
