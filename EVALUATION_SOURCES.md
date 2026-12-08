# Partie 1 — Évaluer les sources

# Évaluation des sources du flux d'avis

Binôme : …

Chiffres obtenus dans [notebooks/01_ingestion.ipynb](notebooks/01_ingestion.ipynb) (partie « Tâche 2 »).

## Vue d'ensemble

| | VoyaNote | StayScore | Questionnaires |
|---|---|---|---|
| Nombre d'enregistrements | 41 lignes, 37 avis distincts | 31 | 57 (25 hôtel 1, 32 hôtel 2) |
| Format et structure | 1 JSON, liste d'objets imbriqués (note, auteur, contenu) | JSON Lines, objets plats | 1 JSON par hôtel : en-tête (hôtel, export, version) + liste `reponses` |
| Échelle de note | 1 à 5 | 1 à 10, demi-points | 3 notes de 1 à 5 (`-1` = sans réponse) + `oui / non / peut-être` |
| Format de date | ISO 8601 UTC avec heure | `jj/mm/aaaa` | `aaaa-mm-jj` (date de départ) |
| Lien avec une réservation (présence, format) | `booking_ref` renseigné à 43,9 % (20 `null`, 3 vides), 3 formats : `49133`, `RES-058346`, `res 41961` | Aucun champ. 2 avis citent `RES-…` dans le texte | `n_reservation` à 100 %, entier |
| Langues | fr 37, en 4 | FR 29, PT 2 | Pas de champ ; commentaires en français |
| Doublons | 4 avis présents deux fois (9,8 %) | 0 | 0 |
| Incohérences relevées (nombre et exemples) | 2 lignes notées 0 (échelle 1-5) ; 1 date en 2017 (04/03/2017) ; 5 textes avec espaces parasites ; titre = texte coupé à 40 caractères | 1 date impossible (`31/02/2016`) ; 1 note à 85 sur 10 | 1 valeur `-1` (`q_chambre`) ; 1 date de départ après l'export (02/01/2017) ; 22,8 % de commentaires vides ; le `RES-50977` cité dans un commentaire ≠ `n_reservation` 44075 |

Entre sources : 5 textes identiques dans VoyaNote et StayScore (même avis publié deux fois), aucun avec les questionnaires.

Taux de remplissage des autres champs : VoyaNote `author.country` 82,9 % ; StayScore `traveller_type` 45,2 % ; questionnaires `commentaire` 77,2 %, `email_client` 100 %.

## Contraintes d'utilisation et de confidentialité

| | VoyaNote | StayScore | Questionnaires |
|---|---|---|---|
| Usage autorisé | Améliorer les services et répondre aux clients. Pas de réutilisation commerciale ni d'entraînement de modèles pour des tiers (art. 3). Pas de réidentification ni de croisement pour contacter l'auteur hors plateforme (art. 4) | Usage interne : qualité et relation client. Analyse automatisée autorisée. Pas de republication du texte hors outils internes (art. 1-2) | Seule finalité de la DPO : aider le service client à répondre aux avis. Marketing, profilage et évaluation individuelle des employés interdits sans nouvelle analyse |
| Durée de conservation | Tant que le partenariat est actif (art. 6) | 24 mois après la publication (art. 4) | 24 mois maximum (DPO) |
| Champs à ne pas conserver ou à masquer | Pseudo et pays : indicatifs, non retenus. `booking_ref` saisi librement : à nettoyer. Noms, coordonnées, chambres dans le texte : à masquer | `reviewer` : non retenu. Noms, coordonnées, chambres dans le texte : à masquer | `email_client` : ne pas copier (DPO point 2), le service client le retrouve par le numéro de réservation. Texte à masquer |
| Obligation de suppression | Avis supprimé sur la plateforme : suppression des copies sous 30 jours. Liste dans l'export `deleted_reviews`, **non reçu** | Aucune demandée, mais 24 mois maximum | Au plus tard 24 mois |

Pour toutes les sources : données masquées 24 mois, brut conservé à accès restreint avec le texte d'origine, source et date d'ingestion tracées pour chaque avis, aucun envoi vers un service externe sans accord de la DPO. Les mentions de santé (blessure, allergie, maladie) ne servent qu'à traiter la réclamation, sans colonne dédiée.

## Champs utiles au service client

Conservés (collection normalisée et table `avis`) :
- identifiant et source : retrouver ou supprimer un avis (DPO point 6) ;
- hôtel, date : requêtes par hôtel et par période, délai de réponse ;
- note ramenée sur 10 : trier et repérer les mauvais avis ;
- texte masqué, langue : savoir quoi répondre et dans quelle langue ;
- numéro de réservation : retrouver le séjour et le contact dans le système de réservation ;
- date de réponse (vide au départ) : requête « sans réponse depuis 48 h ».

Écartés : pseudo, pays, `reviewer`, `traveller_type` (inutiles pour répondre et identifiants en partie) ; e-mail (interdit par la DPO) ; titre VoyaNote (copie du texte) ; `q_recommande` et sous-notes des questionnaires (pas demandés pour l'instant). Ils restent dans le brut, à accès restreint.

## Points à remonter à Karim

- 5 des 9 avis rejetés sont des réclamations graves (gaz, intoxication de 4 personnes, coupure, sécurité). Ils sont dans `avis_rejetes` : à relire à la main.
- Le masquage `masquer()` laisse passer les prénoms et les noms sans civilité (« Claire Dumont », « Lefèvre », enfant « Inès » avec allergie). Il faut la solution de M2-B2 avant l'usage réel.
- L'export `deleted_reviews` de VoyaNote n'est pas dans le dossier : sans lui, on ne peut pas respecter la suppression sous 30 jours.
- Aucune source ne dit si un avis a reçu une réponse : la requête des 48 h suppose que le service client remplisse `reponse_le`.
- 35 % des avis normalisés n'ont pas de réservation reliée (surtout StayScore). 1 lien est douteux (hôtel différent).
- Les e-mails des questionnaires sont gardés dans le brut (« rien perdre ») : à confirmer avec la DPO, ou à retirer du brut.
- Aucune purge automatique à 24 mois n'est mise en place.
