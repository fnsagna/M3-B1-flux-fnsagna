"""Partie 2 — Ranger le flux (tâche 6 : articuler avec PostgreSQL).

Alimente la table PostgreSQL `avis` depuis la collection MongoDB `avis_normalises`.

Lancement : python charger_avis.py
Peut être relancé sans risque : les avis déjà présents sont mis à jour, pas dupliqués.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

# Table des avis : seulement ce qui sert au service client
DDL = """
CREATE TABLE IF NOT EXISTS avis (
    avis_id        TEXT PRIMARY KEY,                       -- source:id d'origine
    source         TEXT NOT NULL,
    hotel_id       INTEGER NOT NULL REFERENCES hotels(hotel_id),
    date_avis      DATE NOT NULL,
    note           NUMERIC(3,1) NOT NULL CHECK (note BETWEEN 0 AND 10),  -- échelle unique sur 10
    texte          TEXT,                                   -- texte masqué
    langue         TEXT,
    reservation_id INTEGER REFERENCES reservations(reservation_id),     -- NULL si pas de lien
    ingere_le      TIMESTAMP NOT NULL,
    reponse_le     TIMESTAMP                               -- NULL tant que personne n'a répondu
);
CREATE INDEX IF NOT EXISTS idx_avis_hotel_date ON avis (hotel_id, date_avis);
CREATE INDEX IF NOT EXISTS idx_avis_reservation ON avis (reservation_id);
"""

UPSERT = """
INSERT INTO avis (avis_id, source, hotel_id, date_avis, note, texte, langue, reservation_id, ingere_le)
VALUES (:avis_id, :source, :hotel_id, :date_avis, :note, :texte, :langue, :reservation_id, :ingere_le)
ON CONFLICT (avis_id) DO UPDATE SET
    note = EXCLUDED.note, texte = EXCLUDED.texte, langue = EXCLUDED.langue,
    reservation_id = EXCLUDED.reservation_id
"""  # reponse_le n'est pas écrasé : c'est le service client qui le remplit


def charger() -> dict:
    mdb = MongoClient(os.environ["MONGO_URL"])[os.environ["MONGO_DB"]]
    engine = create_engine(os.environ["DATABASE_URL"])

    with engine.begin() as cx:
        cx.execute(text(DDL))
        # Réservations qui existent vraiment : on ne relie que celles-là
        existantes = {r[0] for r in cx.execute(text("SELECT reservation_id FROM reservations"))}

        lignes, refs_inconnues = [], 0
        for d in mdb["avis_normalises"].find():
            res = d.get("reservation_id")
            if res is not None and res not in existantes:
                refs_inconnues += 1
                res = None
            lignes.append({
                "avis_id": d["_id"], "source": d["source"], "hotel_id": d["hotel_id"],
                "date_avis": d["date"].date(), "note": d["note"], "texte": d["texte"],
                "langue": d["langue"], "reservation_id": res, "ingere_le": d["ingere_le"],
            })
        if lignes:
            cx.execute(text(UPSERT), lignes)

        total = cx.execute(text("SELECT COUNT(*) FROM avis")).scalar()
        relies = cx.execute(text("SELECT COUNT(*) FROM avis WHERE reservation_id IS NOT NULL")).scalar()
    return {"lus_mongo": len(lignes), "total_postgres": total, "relies": relies,
            "reference_inconnue": refs_inconnues}


if __name__ == "__main__":
    print(charger())
