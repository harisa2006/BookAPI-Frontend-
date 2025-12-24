import flet as ft
import threading
import requests
from backend import start_backend

# ----------------------------------------------------------------------------- 
# Kurze Gesamtübersicht:
# - Dieser File startet zuerst das Flask-Backend (aus backend.start_backend) in
#   einem separaten Thread, damit Backend und Frontend im selben Prozess laufen.
# - Danach startet er die Flet-UI (Frontend) im Browser.
# - Die UI fragt per HTTP (requests) einzelne Bücher beim Backend ab:
#     GET http://localhost:5000/books/<index>
# ----------------------------------------------------------------------------- 

# -----------------------
# 1) Backend im Hintergrund starten
# -----------------------
# Wir starten das Backend in einem separaten Thread, damit ft.app (die Flet-UI)
# im Hauptthread laufen kann. 'daemon=True' sorgt dafür, dass der Thread
# beendet wird, wenn das Hauptprogramm beendet wird.
threading.Thread(target=start_backend, daemon=True).start()

# -----------------------
# 2) Flet-Hauptfunktion (Frontend)
# -----------------------
def main(page: ft.Page):
    # Meta-Infos der Seite
    page.title = "Book Viewer"   # Titel des Browser-Tabs
    page.bgcolor = "pink"       # Hintergrundfarbe der Seite

    # Lokaler State: welches Buch gerade angezeigt wird
    current_index = 0

    # UI-Elemente: Text-Controls für Titel und Autor/Jahr
    # Farbe schwarz explizit gesetzt, so wie du es wolltest
    title = ft.Text("", size=30, weight="bold", color="black")  # Haupttitel
    author = ft.Text("", size=16, color="black")                # Untertitel (Autor • Jahr)

    # --- Eingabefelder für neues Buch (NEU) ---
    title_input = ft.TextField(label="Titel eingeben", width=300)
    author_input = ft.TextField(label="Autor eingeben", width=300)
    year_input = ft.TextField(label="Jahr eingeben", width=300)

    # Zwei Buttons: zurück & weiter
    back_btn = ft.ElevatedButton("← Zurück♥️")
    next_btn = ft.ElevatedButton("♥️Weiter →")

    # -----------------------
    # Funktion: load_book
    # -----------------------
    def load_book(direction=0):
        """
        Lädt ein Buch vom Backend und aktualisiert die UI.
        direction:
          -1 = vorheriges Buch, +1 = nächstes Buch, 0 = aktuelles Buch (z.B. initial load)
        Wichtig:
          - new_index darf nicht < 0 sein (keine negativen Indizes).
          - Wenn der Server 200 zurückgibt, werden Titel & Autor gesetzt.
          - Wenn z.B. 404 zurückkommt (kein Buch), wird der Weiter-Button deaktiviert.
          - page.update() am Ende sorgt dafür, dass Flet die UI neu zeichnet.
        """
        nonlocal current_index  # wir verändern die außerhalb liegende Variable

        # Berechne den gewünschten Index
        new_index = current_index + direction
        if new_index < 0:
            # Abbruch: wir erlauben keine negativen Indizes
            return

        # HTTP-Request an das lokale Backend
        # Hinweis: Da das Backend im gleichen Container/Host läuft, nutzen wir localhost:5000
        r = requests.get(f"http://localhost:5000/books/{new_index}")

        if r.status_code == 200:
            # Erfolgreiche Antwort: JSON mit Buchdaten erwarten
            b = r.json()
            current_index = new_index  # neuen Index setzen

            # UI-Daten aktualisieren
            title.value = b["title"]  # Buch-Titel
            author.value = f"{b['author']} • {b['year']}"  # Autor und Jahr in einem String

            # Buttons anpassen:
            # - Zurück nur aktiv, wenn aktueller Index > 0
            back_btn.disabled = current_index == 0
            # - Weiter aktivieren (falls vorher deaktiviert)
            next_btn.disabled = False
        else:
            # Wenn z.B. 404 kommt (kein Buch an diesem Index), deaktivieren wir "Weiter"
            # Alternativ könnte man auch eine Fehlermeldung anzeigen.
            next_btn.disabled = True

        # Wichtig: Flet anweisen, die Anzeige zu aktualisieren
        page.update()

    # -----------------------
    # Funktion: Buch hinzufügen (NEU)
    # -----------------------
    def add_book_clicked(e):
        """
        Sammelt die Eingabefelder und schickt ein POST an /books.
        Bei Erfolg zeigt es eine SnackBar und lädt das neu hinzugefügte Buch.
        """
        nonlocal current_index  # wir wollen ggf. den Index setzen, um das neue Buch anzuzeigen

        # Einfache Validierung / Konvertierung
        if not title_input.value or not author_input.value or not year_input.value:
            page.snack_bar = ft.SnackBar(ft.Text("Bitte alle Felder ausfüllen 😅"))
            page.snack_bar.open = True
            page.update()
            return

        try:
            year_val = int(year_input.value)
        except ValueError:
            page.snack_bar = ft.SnackBar(ft.Text("Das Jahr muss eine Zahl sein 😬"))
            page.snack_bar.open = True
            page.update()
            return

        data = {
            "title": title_input.value,
            "author": author_input.value,
            "year": year_val
        }

        try:
            r = requests.post("http://localhost:5000/books", json=data)
        except Exception as ex:
            page.snack_bar = ft.SnackBar(ft.Text(f"Server nicht erreichbar: {ex}"))
            page.snack_bar.open = True
            page.update()
            return

        if r.status_code == 201:
            new_book = r.json()
            # Setze current_index auf das neue Buch und lade es
            try:
                current_index = int(new_book.get("id", current_index))
            except Exception:
                # falls id fehlt oder nicht-int, behalten wir den aktuellen index
                pass

            # UI Feedback + Felder leeren
            page.snack_bar = ft.SnackBar(ft.Text("Buch erfolgreich hinzugefügt! 🎉"))
            page.snack_bar.open = True

            title_input.value = ""
            author_input.value = ""
            year_input.value = ""

            # lade das neu hinzugefügte buch
            load_book(0)
        else:
            # Fehler anzeigen (z.B. 400)
            try:
                err = r.json().get("error", "Fehler")
            except Exception:
                err = f"Fehler: {r.status_code}"
            page.snack_bar = ft.SnackBar(ft.Text(f"Fehler beim Hinzufügen: {err}"))
            page.snack_bar.open = True
            page.update()

    # -----------------------
    # Buttons-Events verbinden
    # -----------------------
    back_btn.on_click = lambda e: load_book(-1)
    next_btn.on_click = lambda e: load_book(1)

    # Add-Button erstellen
    add_btn = ft.ElevatedButton("Buch hinzufügen", on_click=add_book_clicked)

    # -----------------------
    # Layout / UI zusammenbauen
    # -----------------------
    # Wir fügen eine Column hinzu, die das Panel mit Buttons und Text enthält.
    # Wichtige UI-Parameter:
    # - alignment / horizontal_alignment steuern die Positionierung.
    # - Container: Hintergrund (bgcolor), padding und border_radius geben das Panel-Look.
    page.add(
        ft.Column(
            [
                ft.Container(
                    content=ft.Row(
                        [
                            # Linker Bereich: Zurück-Button
                            back_btn,

                            # Mittlerer Bereich: Titel + Autor (zentriert)
                            ft.Column(
                                [title, author],
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER
                            ),

                            # Rechter Bereich: Weiter-Button
                            next_btn
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,  # verteilt die drei Bereiche
                    ),
                    padding=20,          # Innenabstand des Containers
                    bgcolor="#EBEDFF",   # hellblauer Hintergrund des Panels
                    border_radius=12     # abgerundete Ecken
                ),

                # ---- NEUES Panel: Eingabefelder zum Hinzufügen eines Buches ----
                ft.Container(
                    content=ft.Column(
                        [
                            title_input,
                            author_input,
                            year_input,
                            add_btn
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    ),
                    padding=20,
                    bgcolor="#FFD7E8",
                    border_radius=12
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,               # vertikale Ausrichtung der Column
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,   # horizontale Ausrichtung
            expand=True                                           # Column füllt den verfügbaren Platz
        )
    )

    # -----------------------
    # Initiales Laden: erstes Buch anzeigen
    # -----------------------
    load_book(0)  # lädt das Buch mit Index 0 beim Start der App

# -----------------------
# 3) Flet-App starten
# -----------------------
# ft.app startet die Flet-Anwendung und öffnet sie im Web-Browser.
# view=ft.WEB_BROWSER sorgt dafür, dass ein Browser-Tab geöffnet wird.
# port=8550 ist der lokale Port für das Frontend.
ft.app(target=main, view=ft.WEB_BROWSER, port=8550)
