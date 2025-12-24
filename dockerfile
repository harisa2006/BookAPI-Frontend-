FROM python:3.11-slim
# ------------------------------------------------------------
# Basis-Image:
# Ein sehr leichtes Python-Image (Debian Slim) mit Python 3.11.
# Flet funktioniert NICHT mit Python 3.13 – 3.11 ist korrekt!
# ------------------------------------------------------------

WORKDIR /app
# ------------------------------------------------------------
# Setzt das Arbeitsverzeichnis IM Container auf /app.
# Alle folgenden Befehle laufen dort.
# Alles, was du kopierst, landet ebenfalls darin.
# ------------------------------------------------------------

COPY requirements.txt .
# ------------------------------------------------------------
# Kopiert NUR die Datei requirements.txt aus deinem Projekt
# in das Arbeitsverzeichnis /app im Container.
# ------------------------------------------------------------

RUN pip install --no-cache-dir -r requirements.txt
# ------------------------------------------------------------
# Installiert die Python-Abhängigkeiten:
# - flask
# - flet
# - requests
# Kein Cache = spart Speicher im Container.
# ------------------------------------------------------------

COPY . .
# ------------------------------------------------------------
# Kopiert ALLE restlichen Dateien aus deinem Projektordner
# in den Container nach /app.
#
# Dazu gehören:
#   - bookflet.py
#   - backend.py
#   - docker-compose.yml (optional)
#   - alles andere, was im Ordner liegt
# ------------------------------------------------------------

CMD ["python", "bookflet.py"]
# ------------------------------------------------------------
# Startet dein Frontend (Flet).
# bookflet.py startet dann das Backend automatisch im Thread.
#
# Das bedeutet:
#   - Flask läuft auf http://localhost:5000
#   - Flet läuft auf http://localhost:8550
#
# Genau SO wolltest du es haben :)
# ------------------------------------------------------------
