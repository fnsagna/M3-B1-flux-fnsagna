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

## Comment sont normalisées les données

La normalisation se fait dans la fonction `convertir()` du notebook (« Tâche 6 »). Chaque avis brut est converti vers un schéma commun, ou rejeté avec un motif.

| Champ | VoyaNote | StayScore | Questionnaires |
|---|---|---|---|
| `hotel_id` | « Lisboa » → 1, « Algarve » → 2 | `EA-LIS` → 1, `EA-ALG` → 2 | `hotel_id` de l'en-tête du fichier |
| `date` | ISO UTC converti en date-heure | `jj/mm/aaaa` lu avec `strptime` | `date_depart` |
| `note` (sur 10) | `rating` × 10 / `scale`, donc × 2 | telle quelle | moyenne des 3 notes valides × 2 (`-1` ignoré) |
| `texte` | `content.body`, nettoyé puis masqué avec `masquer()` | `text`, même traitement | `commentaire`, même traitement |
| `langue` | `lang` | `language` en minuscules | « fr » (supposé, pas de champ) |
| `reservation_id` | entier extrait de `booking_ref` (3 formats), sinon `RES-…` cherché dans le texte | `RES-…` cherché dans le texte, sinon `null` | `n_reservation` |

Champs ajoutés : `source`, `ingere_le` (repris du brut), `reponse_le` (vide). Pseudos, e-mails et pays ne sont pas copiés.

### Critères de rejet

Un avis rejeté est compté dans `avis_rejetes` avec son motif. Il reste dans le brut.

- Note hors échelle : entre 1 et le maximum de l'échelle (écarte la note 0 de VoyaNote et le 85 de StayScore).
- Date impossible (ex. `31/02/2016`).
- Date après le 31/12/2016, fin de la période des exports.
- Hôtel inconnu.
- Aucune note valide (questionnaire dont les trois notes sont à `-1`).
- Doublon entre sources : même hôtel, même jour, même texte non vide. Priorité : VoyaNote, puis StayScore, puis questionnaires.

Les doublons dans une même source sont fusionnés dès l'ingestion par l'`_id` unique : ce ne sont pas des rejets.

## Résumé

| | Nombre |
|---|---|
| Avis bruts (MongoDB) | 125 |
| Avis normalisés | 116 |
| Avis rejetés | 9 |
| Avis dans la table PostgreSQL `avis` | 116 |
| Avis reliés à une réservation | 75 (64,7 %) |

Relancer l'ingestion ne crée aucun doublon. Le notebook s'exécute sans erreur.

Points d'attention :
- 5 des 9 rejets sont des réclamations graves (gaz, intoxication, coupure) : à relire dans `avis_rejetes`.
- `masquer()` ne voit pas les prénoms ni les noms sans civilité.
- L'export `deleted_reviews` de VoyaNote n'a pas été fourni.
- Aucune source n'indique si un avis a reçu une réponse : la requête des 48 h suppose que le service client remplisse `reponse_le`.
- Il reste à compléter la ligne « Binôme : … » de `EVALUATION_SOURCES.md`.
