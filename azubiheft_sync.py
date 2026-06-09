#!/usr/bin/env python3
import os, sys, requests, json
from datetime import datetime, timedelta
from azubiheftApi import azubiheftApi

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
DATABASE_ID  = os.environ["NOTION_DATABASE_ID"]
AZUBI_USER   = os.environ["AZUBIHEFT_USER"]
AZUBI_PASS   = os.environ["AZUBIHEFT_PASS"]

DAUER = "8:00"
ART   = 2
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"]

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

def alle_zeilen():
    # Holt ALLE Zeilen ohne Filter (zur Diagnose)
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    r = requests.post(url, headers=NOTION_HEADERS, json={})
    r.raise_for_status()
    return r.json()["results"]

def main():
    zeilen = alle_zeilen()
    print(f"=== DIAGNOSE: {len(zeilen)} Zeilen in der Datenbank gefunden ===")

    if zeilen:
        # Spaltennamen der ersten Zeile ausgeben
        spalten = list(zeilen[0]["properties"].keys())
        print("Vorhandene Spaltennamen:")
        for s in spalten:
            print(f"   '{s}'")
        print("---")

    # Pro Zeile: Werte der Checkbox-Spalten zeigen
    for z in zeilen:
        props = z["properties"]
        name = ""
        for v in props.values():
            if v.get("type") == "title":
                name = "".join(t.get("plain_text","") for t in v.get("title", []))
                break
        uebertragen = props.get("Übertragen", {}).get("checkbox", "SPALTE FEHLT")
        erledigt    = props.get("Erledigt", {}).get("checkbox", "SPALTE FEHLT")
        print(f"Zeile '{name[:30]}': Übertragen={uebertragen}, Erledigt={erledigt}")

if __name__ == "__main__":
    main()
