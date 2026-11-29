# Briefwerkstatt für Ubuntu

Markdown-Briefe als PDF im deutschen DIN-orientierten Briefformat mit KOMA-Script (`scrlttr2`), Adressfeld für Fensterbriefumschläge und Falzmarken.

## 1. Installation

Installiere die Abhängigkeiten:

```bash
sudo apt update
sudo apt install pandoc python3-yaml latexmk texlive-latex-recommended \
  texlive-latex-extra texlive-lang-german texlive-fonts-recommended tex-live-xelatex
```

Das LaTeX-Paket `scrlttr2` ist Teil von KOMA-Script und wird über TeX Live bereitgestellt. Pandoc dokumentiert die PDF-Erstellung mit LaTeX als Standardweg; siehe https://pandoc.org/installing.html und https://pandoc.org/MANUAL.html.

Mache die Hilfsprogramme ausführbar:

```bash
chmod +x bin/brief bin/brief-neu
```

Passe anschließend `config/template.yaml` mit deinen echten Absenderdaten an.

## 2. Einen Brief erstellen

Erzeuge eine neue Markdown-Datei:

```bash
./bin/brief-neu an-versicherung
```

Öffne die angelegte Datei `briefe/an-versicherung.md` in deinem bevorzugten Editor. Die Angaben zwischen den beiden `---`-Zeilen sind Metadaten im YAML-Format. Darunter steht der eigentliche Brieftext in Markdown.

Beispiel:

```markdown
---
empfaenger:
  firma: "Beispiel GmbH"
  name: "Frau Erika Beispiel"
  zusatz: "Kundenservice"
  strasse: "Geschäftsstraße 25"
  plz: "48143"
  ort: "Münster"
datum: "19. Oktober 2023"
betreff: "Anfrage zu Ihrem Angebot"
anrede: "Sehr geehrte Frau Beispiel,"
grussformel: "Mit freundlichen Grüßen"
dateiname: "an-beispielfirma"
---

vielen Dank für Ihr Angebot.

Ich freue mich auf Ihre Rückmeldung.
```

Erzeuge das PDF:

```bash
./bin/brief briefe/an-versicherung.md
```

Standardmäßig liegt das PDF in `pdf/`. Alternativ kann ein Ausgabeort angeben werden:

```bash
./bin/brief briefe/an-versicherung.md -o ~/Dokumente/an-versicherung.pdf
```

## 3. Hinweise

- Das Layout verwendet KOMA-Scripts Briefklasse `scrlttr2` mit der Briefoption `DIN` und Falzmarken.
- Prüfung vor dem Versand mit Probedruck unde einem konkreten Drucker und Fensterumschlag. Druckertreiber, Umschlagtyp und Falz beeinflussen, ob die Anschrift im Fenster sitzt.
- Die Vorlage ist DIN-orientiert.
- Das Skript schreibt neben dem PDF auch eine `.tex`-Datei als Diagnose-/Zwischendatei.
- Für lange Briefe sorgt LaTeX für Seitenumbrüche; bei mehrseitigen Briefen muss die gewünschte Folgeseitengestaltung getestet werden.
- Alle Dateien bleiben lokal auf deinem Rechner.

## 4. Fehlersuche

**`pandoc: command not found`**
Installiere Pandoc: `sudo apt install pandoc`

**`latexmk: command not found`**
Installiere `latexmk` und die TeX-Live-Pakete aus Abschnitt 1.

**LaTeX meldet ein fehlendes Paket**
Installiere die genannten TeX-Live-Pakete erneut bzw. lies die Paketbezeichnung aus der Fehlermeldung.

**Adressfenster sitzt nicht richtig**
Drucke bei 100 % Skalierung (keine Option „An Seite anpassen“) und vergleiche das Anschriftenfeld mit deinem Fensterumschlag. Je nach Umschlagtyp kann eine Anpassung der KOMA-Script-Briefoptionen nötig sein.
