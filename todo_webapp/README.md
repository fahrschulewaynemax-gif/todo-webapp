# Aufgaben-Manager — Multi-User Web-App

Eine moderne, dunkle Kanban-Board-Web-App, bei der sich jede Person ein
eigenes Konto anlegt und ihre eigenen Aufgaben verwaltet.

## Funktionen

- Registrierung & Login (Passwörter werden sicher gehasht gespeichert)
- Jeder Benutzer sieht **nur seine eigenen** Aufgaben
- Drei Spalten: **Offen → In Bearbeitung → Fertig**
- Aufgaben hinzufügen, Status per Klick ändern, Titel per Klick bearbeiten, löschen
- Statistik-Übersicht (offen / in Bearbeitung / erledigt + Prozent)
- Responsive Dark-Mode-Design
- Daten werden dauerhaft in einer SQLite-Datenbank (`app.db`) gespeichert

## Installation & Start

Voraussetzung: Python 3.9+

```bash
cd todo_webapp

# (Empfohlen) virtuelle Umgebung anlegen
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Abhängigkeiten installieren (nur Flask wird benötigt)
pip install -r requirements.txt

# App starten
python app.py
```

Anschließend im Browser öffnen:
```
http://127.0.0.1:5000
```

Beim ersten Start wird automatisch eine `app.db` (SQLite-Datenbank) im
Projektordner angelegt. Dort werden Benutzer und Aufgaben gespeichert.

## Erste Schritte

1. Auf der Startseite **„Jetzt registrieren“** klicken
2. Benutzernamen + Passwort wählen (mind. 4 Zeichen)
3. Nach der Registrierung wirst du automatisch eingeloggt
4. Aufgaben über das Eingabefeld oben hinzufügen
5. Mit den Buttons „Starten“ / „Fertig“ / „Zurück“ den Status ändern
6. Auf einen Aufgabentitel klicken, um ihn zu bearbeiten
7. Mit dem Mülleimer-Symbol Aufgaben löschen

Jeder Benutzer kann sich oben rechts wieder **abmelden**. Beim erneuten
Anmelden sind alle eigenen Aufgaben weiterhin vorhanden.

## Projektstruktur

```
todo_webapp/
├── app.py              # Flask-Routen, Auth, REST-API
├── database.py         # SQLite-Datenzugriff (Benutzer & Tasks)
├── requirements.txt
├── app.db              # wird automatisch erstellt (SQLite)
├── templates/
│   ├── base.html        # gemeinsames Grundgerüst
│   ├── login.html
│   ├── register.html
│   └── index.html       # Kanban-Board
└── static/
    ├── style.css         # Dark-Mode-Design
    └── app.js            # Frontend-Logik (fetch-API)
```

## Hinweise für den produktiven Einsatz

- Ändere `app.config["SECRET_KEY"]` in `app.py` auf einen zufälligen,
  geheimen Wert.
- Starte die App nicht mit `debug=True` im Internet — verwende stattdessen
  einen WSGI-Server wie `gunicorn` oder `waitress` hinter einem Reverse
  Proxy (z. B. nginx) und aktiviere HTTPS.
- Für viele gleichzeitige Benutzer empfiehlt sich statt SQLite eine
  Datenbank wie PostgreSQL — die Funktionen in `database.py` müssten dafür
  entsprechend angepasst werden.
