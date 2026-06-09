#!/usr/bin/env python3
import os, sys, requests
from datetime import datetime, timedelta
from azubiheftApi import azubiheftApi

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID  = os.environ["NOTION_DATABASE_ID"]
AZUBI_USER   = os.environ["AZUBIHEFT_USER"]
AZUBI_PASS   = os.environ["AZUBIHEFT_PASS"]

# --- Selbst anpassen ---
DAUER = "8:00"   # Dauer pro Schultag
ART   = 2        # Eintragsart in Azubiheft (Hinweis: für Berufsschule, am Test prüfen)
# ------------------------

TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"]

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

def offene_wochen():
    # Holt alle Wochen, die zum Übertragen markiert, aber noch nicht erledigt sind
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    body = {"filter": {"and": [
        {"property": "Übertragen", "checkbox": {"equals": True}},
        {"property": "Erledigt",   "checkbox": {"equals": False}},
    ]}}
    r = requests.post(url, headers=NOTION_HEADERS, json=body)
    r.raise_for_status()
    return r.json()["results"]

def feld_text(props, name):
    # Liest den Textinhalt einer Spalte aus (Title- oder Text-Spalte)
    p = props.get(name, {})
    if p.get("type") == "title":
        teile = p.get("title", [])
    else:
        teile = p.get("rich_text", [])
    return "".join(t.get("plain_text", "") for t in teile).strip()

def erledigt_markieren(page_id):
    # Setzt das Häkchen "Erledigt", damit die Woche nicht doppelt eingetragen wird
    url = f"https://api.notion.com/v1/pages/{page_id}"
    body = {"properties": {"Erledigt": {"checkbox": True}}}
    requests.patch(url, headers=NOTION_HEADERS, json=body).raise_for_status()

def main():
    wochen = offene_wochen()
    if not wochen:
        print("Keine markierten Wochen zum Übertragen gefunden.")
        return

    session = azubiheftApi.Session()
    session.login(AZUBI_USER, AZUBI_PASS)
    if not session.isLoggedIn():
        print("Azubiheft-Login fehlgeschlagen", file=sys.stderr)
        sys.exit(1)

    for woche in wochen:
        props = woche["properties"]
        start_str = props["Startdatum"]["date"]["start"]   # z. B. "2026-05-17"
        start = datetime.strptime(start_str, "%Y-%m-%d")
        # Auf den Montag dieser Woche normalisieren (zur Sicherheit)
        montag = start - timedelta(days=start.weekday())

        for i, tag in enumerate(TAGE):
            text = feld_text(props, tag)
            if not text or text.upper() == "FEIERTAG":
                print(f"Übersprungen {tag} ({montag + timedelta(days=i):%Y-%m-%d}): leer/Feiertag")
                continue
            datum = montag + timedelta(days=i)
            session.writeReport(datum, text, DAUER, ART)
            print(f"Eingetragen: {datum:%Y-%m-%d} ({tag}) – {text[:40]}")

        erledigt_markieren(woche["id"])

    session.logout()
    print("Fertig.")

if __name__ == "__main__":
    main()
