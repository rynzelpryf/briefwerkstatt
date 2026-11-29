FROM python:3.14-alpine3.23

# Systempakete für Pandoc und XeLaTeX (inkl. deutscher Sprachpakete & Schriften)
RUN apt-get update && apt-get install -y --no-install-recommends \
    pandoc \
    texlive-xetex \
    texlive-latex-recommended \
    texlive-latex-extra \
    texlive-lang-german \
    lmodern \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Python-Abhängigkeiten installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Projektdateien kopieren
COPY . .

# Sicherstellen, dass Ausgabe- und Arbeitsverzeichnisse existieren
RUN mkdir -p /app/briefe /app/pdf /app/config/absender

EXPOSE 5000

CMD ["python3", "app.py"]