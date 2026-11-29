#!/usr/bin/env python3
"""Lokale Weboberfläche für die Briefwerkstatt."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml
from flask import Flask, abort, render_template, request, send_from_directory

ROOT = Path(__file__).resolve().parent
LETTERS = ROOT / "briefe"
SENDERS = ROOT / "config" / "absender"
PDF_DIR = ROOT / "pdf"
SAMPLE = LETTERS / "beispiel.md"
FIELD_LABELS = {
    "absender": "Absender", "datum": "Datum", "betreff": "Betreff",
    "anrede": "Anrede", "grussformel": "Grußformel",
    "dateiname": "PDF-Dateiname (ohne Erweiterung)", "empfaenger": "Empfängeranschrift",
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


def load_senders():
    """Lädt alle flachen Absenderkonfigurationen aus YAML-Dateien."""
    result = []
    for path in sorted(SENDERS.glob("*.yaml")):
        sender_id = path.stem
        if not re.fullmatch(r"[A-Za-z0-9_-]+", sender_id):
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if isinstance(data, dict):
            result.append({"id": sender_id, "label": f"{sender_id} — {data.get('name', sender_id)}"})
    return result


def sample_metadata_and_body():
    text = SAMPLE.read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", text, re.S)
    if not match:
        raise ValueError(f"Kein YAML-Frontmatter in {SAMPLE}")
    metadata = yaml.safe_load(match.group(1)) or {}
    return metadata, match.group(2).rstrip() + "\n"


def safe_stem(value):
    value = (value or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Dateiname: nur Buchstaben, Zahlen, Bindestrich und Unterstrich verwenden.")
    return value


def compose_markdown(metadata, body):
    return "---\n" + yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, default_flow_style=False) + "---\n\n" + body.rstrip() + "\n"


@app.route("/", methods=["GET", "POST"])
def index():
    try:
        defaults, default_body = sample_metadata_and_body()
        senders = load_senders()
        if not senders:
            raise ValueError("Keine gültigen Absender-YAML-Dateien in config/absender gefunden.")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return render_template("index.html", error=str(exc), senders=[], fields=[], values={}, body="", filename="", log="", pdf_url=None), 500

    fields = [key for key in defaults if key != "absender"]
    values = dict(defaults)
    body, filename, log, pdf_url, message, error = default_body, "", "", None, "", ""

    if request.method == "POST":
        values.update({key: request.form.get(key, "") for key in fields})
        values["absender"] = request.form.get("absender", "")
        body = request.form.get("body", "")
        filename = request.form.get("filename", "")
        action = request.form.get("action", "save")
        try:
            stem = safe_stem(filename)
            if not stem:
                raise ValueError("Bitte einen Dateinamen für die Markdown-Datei angeben.")
            if values["absender"] not in {s["id"] for s in senders}:
                raise ValueError("Bitte einen verfügbaren Absender auswählen.")
            if not body.strip():
                raise ValueError("Der Brieftext darf nicht leer sein.")
            pdf_stem = safe_stem(values.get("dateiname") or stem)
            values["dateiname"] = pdf_stem
            target = (LETTERS / f"{stem}.md").resolve()
            if target.parent != LETTERS.resolve():
                raise ValueError("Ungültiger Speicherpfad.")
            target.write_text(compose_markdown(values, body), encoding="utf-8")
            message = f"Markdown-Datei gespeichert: briefe/{target.name}"
            if action == "build":
                command = [sys.executable, str(ROOT / "bin" / "brief"), str(target)]
                completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
                log = "$ " + " ".join(command) + "\n" + completed.stdout
                if completed.stderr:
                    log += completed.stderr
                if completed.returncode != 0:
                    error = f"PDF-Erstellung fehlgeschlagen (Exit-Code {completed.returncode})."
                else:
                    # Der Build-Mechanismus meldet den tatsächlichen, vom Skript gewählten Zielpfad.
                    match = re.search(r"PDF erfolgreich erstellt:\s*(.+)", completed.stdout)
                    if match:
                        generated = Path(match.group(1).strip()).resolve()
                        if generated.parent == PDF_DIR.resolve() and generated.is_file():
                            pdf_url = "/pdf/" + generated.name
                    message = "PDF erfolgreich erstellt." if pdf_url else "Build erfolgreich; PDF-Datei wurde nicht am erwarteten Ort gefunden."
            elif action != "save":
                raise ValueError("Unbekannte Aktion.")
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            error = str(exc)

    return render_template("index.html", error=error, message=message, senders=senders,
                           fields=fields, values=values, body=body, filename=filename,
                           log=log, pdf_url=pdf_url)


@app.get("/pdf/<path:filename>")
def download_pdf(filename):
    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        abort(404)
    return send_from_directory(PDF_DIR, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
