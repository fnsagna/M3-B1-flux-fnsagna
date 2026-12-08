# Partie 2 — Ranger le flux

# Requêtes d'extraction

Les requêtes sont exécutées dans [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 7 » et « Tâche 8 »).
Prérequis : `docker compose up -d`, `.env` copié depuis `env`, avoir lancé le notebook jusqu'à la normalisation.
Dans tous les cas : `avis = mdb["avis_normalises"]`. Notes sur 10, hôtel 1 = Lisbonne, hôtel 2 = Algarve.

## Tâche 5 — Requêtes MongoDB pour le service client

## 1. Avis d'une période

- Besoin : voir ce qui a été publié sur une période (ici juillet 2016).
- Base et collection : MongoDB, `avis_normalises`
- Requête :

```python
debut, fin = datetime(2016, 7, 1), datetime(2016, 8, 1)   # début inclus, fin exclue
list(avis.find({"date": {"$gte": debut, "$lt": fin}},
               {"date": 1, "hotel_id": 1, "note": 1, "texte": 1}).sort("date", -1))
```

- Résultat sur le jeu actuel : 19 avis.
- Pour la relancer : changer `debut` et `fin`.

## 2. Avis d'un hôtel

- Besoin : suivre les avis d'un seul établissement.
- Base et collection : MongoDB, `avis_normalises`
- Requête :

```python
list(avis.find({"hotel_id": 2}, {"date": 1, "note": 1, "texte": 1}).sort("date", -1))
```

- Résultat sur le jeu actuel : 59 avis pour l'hôtel 2 (Algarve), 57 pour l'hôtel 1.
- Pour la relancer : changer `hotel_id` (1 ou 2).

## 3. Avis par note

- Besoin : traiter d'abord les mauvais avis.
- Base et collection : MongoDB, `avis_normalises`
- Requête :

```python
list(avis.find({"note": {"$lte": 4}}, {"hotel_id": 1, "date": 1, "note": 1, "texte": 1}).sort("note", 1))
```

- Résultat sur le jeu actuel : 40 avis à 4/10 ou moins.
- Pour la relancer : changer le seuil `4`. Pour une plage : `{"$gte": 7, "$lte": 10}`.

## 4. Avis sans réponse depuis plus de 48 h

- Besoin : ne laisser aucun client sans réponse plus de deux jours.
- Base et collection : MongoDB, `avis_normalises`
- Requête :

```python
MAINTENANT = datetime(2016, 12, 31, 23, 59, 59)   # fin du jeu de données
list(avis.find({"reponse_le": None, "date": {"$lte": MAINTENANT - timedelta(hours=48)}},
               {"hotel_id": 1, "date": 1, "note": 1, "texte": 1}).sort("date", 1))
```

- Résultat sur le jeu actuel : 114 avis. Aucune source ne fournit la réponse, donc `reponse_le` est vide partout. Les 2 autres avis de 2016 ont moins de 48 h par rapport à la fin du jeu.
- Pour la relancer : remplacer `MAINTENANT` par `datetime.now()` en production, et renseigner `reponse_le` quand une réponse est envoyée.

## 5. Mauvais avis sans réponse, par hôtel

- Besoin : voir la charge de travail par hôtel.
- Base et collection : MongoDB, `avis_normalises`
- Requête :

```python
list(avis.aggregate([
    {"$match": {"note": {"$lte": 4}, "reponse_le": None}},
    {"$group": {"_id": "$hotel_id", "nb": {"$sum": 1}, "note_moyenne": {"$avg": "$note"}}},
    {"$sort": {"_id": 1}},
]))
```

- Résultat sur le jeu actuel : hôtel 1 : 24 avis (note moyenne 3,1) ; hôtel 2 : 16 avis (2,8).
- Pour la relancer : changer le seuil de note.

## Tâche 6 — Requête PostgreSQL (avis reliés aux réservations)

## 6. Séjour derrière un mauvais avis

- Besoin : retrouver la réservation d'un avis pour contacter le client et comprendre le séjour.
- Base et table : PostgreSQL, `avis` joint à `reservations`
- Requête :

```sql
SELECT a.avis_id, a.note, r.arrival_date,
       r.stays_in_week_nights + r.stays_in_weekend_nights AS nuits,
       r.market_segment, r.is_canceled, r.reservation_status
FROM avis a JOIN reservations r USING (reservation_id)
WHERE a.note <= 4
ORDER BY a.note, a.avis_id;
```

- Résultat sur le jeu actuel : 21 avis à 4/10 ou moins ont une réservation reliée (sur 40).
- Pour la relancer : lancer d'abord `python charger_avis.py` pour que la table soit à jour. Changer le seuil `4`.
