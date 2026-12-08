# Rapport final — M3-B1 : où est fait chaque tâche

Le notebook, `EVALUATION_SOURCES.md`, `REQUETES.md`, `charger_avis.py` et `docker-compose.yml` portent chacun un titre « Partie 1 » ou « Partie 2 ».

Environnement : conda `parcours-data`. Services : `docker compose up -d` (PostgreSQL + MongoDB).

## Partie 1 — Évaluer les sources

| Tâche | Fait dans |
|---|---|
| 2. Démarrer : ouvrir les trois exports | [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (chargement des exports, comptes) |
| 3. Explorer : champs, remplissage, langues, doublons, incohérences | [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 2 »), constats chiffrés dans la cellule « Constats » |
| 4. Évaluer : conditions, durées, masquage, champs utiles | [EVALUATION_SOURCES.md](EVALUATION_SOURCES.md) |

## Partie 2 — Ranger le flux

| Tâche | Fait dans |
|---|---|
| 2. Lancer MongoDB | [docker-compose.yml](docker-compose.yml) (service `mongo`, `127.0.0.1`, volume `mongodata`) ; test de connexion dans [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 4 ») |
| 3. Ingérer le brut sans doublon | [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 5 »), collection `avis_bruts`, contrôle avant/après 2e exécution |
| 4. Normaliser, masquer, compter les rejets | [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 6 »), collections `avis_normalises` et `avis_rejetes` ; schéma et rejets dans la cellule « Schéma retenu et rejets » ; masquage : `masquer()` de [masquage.py](masquage.py) |
| 5. Requêter | [REQUETES.md](REQUETES.md) ; code exécuté dans [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 7 ») |
| 6. Articuler avec PostgreSQL | [charger_avis.py](charger_avis.py) (crée et alimente la table `avis`) ; appel et liens avec les réservations dans [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (« Tâche 8 »), justification dans « MongoDB ou PostgreSQL ? » |

## Livrables

1. Fiche d'évaluation : [EVALUATION_SOURCES.md](EVALUATION_SOURCES.md)
2. Service MongoDB : [docker-compose.yml](docker-compose.yml)
3. Notebook : [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (exécuté, sorties visibles)
4. Requêtes : [REQUETES.md](REQUETES.md)
5. Table `avis` et son script : [charger_avis.py](charger_avis.py)

## Résultats clés

- Brut : 125 avis (VoyaNote 37, StayScore 31, questionnaires 57). Relancer l'ingestion ne crée aucun doublon.
- Normalisés : 116. Rejetés : 9 (2 notes hors échelle, 2 dates après la période, 1 date impossible, 4 doublons entre sources).
- PostgreSQL : 116 avis, dont 75 reliés à une réservation (64,7 %).

## Points d'attention

Voir « Points à remonter à Karim » dans [EVALUATION_SOURCES.md](EVALUATION_SOURCES.md) : réclamations graves rejetées, limites de `masquer()`, export `deleted_reviews` manquant, pas de donnée de réponse.

Pour relancer : copier `env` en `.env`, `docker compose up -d`, exécuter le notebook, puis `python charger_avis.py`.
