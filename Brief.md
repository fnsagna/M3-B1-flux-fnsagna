## Énoncé du brief

### Contexte du projet

Lundi 9h, au bureau. Karim :

> #### Tâches
> 
> « La DPO a validé, sous conditions. On reçoit maintenant tout le flux d'avis : les deux plateformes de réservation et le questionnaire de fin de séjour. Trois exports, trois formats, évidemment. Le service client veut s'en servir dès le mois prochain.

> #### Tâches

> #### Tâches
> 
> Avant d'écrire la moindre ligne d'ingestion, mettez-vous à deux et regardez ce qu'on a vraiment reçu. Qu'est-ce qu'il y a dans chaque champ ? Qu'est-ce qui manque ? Est-ce qu'on a le droit de tout garder ? Les conditions des plateformes sont dans le dossier, je ne les ai pas lues.

> #### Tâches

> #### Tâches
> 
> Ensuite, je vous demande d'ordonner ces flux : Le brut va dans une base MongoDB : les formats bougent tout le temps, on ne veut pas casser l'ingestion à chaque changement. Ce qui est propre et utile va dans PostgreSQL, à côté des réservations.»

#### Tâches

##### 

Partie 1 — En binôme : évaluer les sources (1 h 30)

#### Tâches

2.  Démarrer (15 min) : cloner le squelette, ouvrir les trois exports de `data/flux/`.
3.  Explorer (45 min) : pour chaque source, relever les champs, leur type, leur taux de remplissage, les langues, les doublons et les incohérences (dates, notes sur des échelles différentes, identifiants de réservation absents ou mal formés). Comparer les trois formats.
4.  Évaluer (30 min) : à partir des conditions d'utilisation fournies et de la note de la DPO, préciser pour chaque source ce qu'on peut stocker, combien de temps, et ce qui doit être masqué. Relier chaque contrainte au besoin du service client. Une source ou un champ inutile au besoin doit-il être conservé ?

##### 

Partie 2 — En binôme : ranger le flux (3 h 20)

#### Tâches

2.  Lancer MongoDB (20 min) : ajouter le service au `docker-compose.yml`, sur `127.0.0.1`, avec un volume. Vérifier la connexion depuis Python.
3.  Ingérer (45 min) : charger les trois exports dans une collection de brut, sans rien perdre. Ajouter à chaque document sa source et sa date d'ingestion. Relancer l'ingestion ne doit pas créer de doublons.
4.  Normaliser (50 min) : définir un schéma commun (identifiant, source, date, note sur une échelle unique, texte, langue, numéro de réservation s'il existe) et produire une collection normalisée. Masquer les données personnelles avec la solution retenue en M2-B2, ou à défaut avec la fonction `masquer()` fournie. Compter ce qui est rejeté, et pourquoi.
5.  Requêter (40 min) : écrire les requêtes dont le service client aura besoin (avis d'une période, par hôtel, par note, sans réponse depuis plus de 48 h) et les consigner dans `REQUETES.md`.
6.  Articuler avec PostgreSQL (45 min) : créer la table `avis` et l'alimenter depuis la collection normalisée. Relier les avis aux réservations quand c'est possible. Combien d'avis peuvent être reliés ? Qu'est-ce que cela change pour le service client ?

### Modalités pédagogiques

Travail en binôme, avec rendu commun. 5h sont impartis pour ce brief

### Modalités d'évaluation

évaluation sur les livrables rendus

### Critères de performance

-   1\. Chaque source est décrite par des constats chiffrés (remplissage, doublons, incohérences), pas seulement par la liste de ses champs.
-   2\. Les contraintes d'utilisation et de confidentialité sont relevées par source et reliées au besoin du service client.
-   3\. L'ingestion conserve le brut, trace la source et peut être relancée sans doublon.
-   4\. Le schéma commun est justifié, et les rejets sont comptés et expliqués.
-   5\. Les requêtes répondent aux besoins du service client et sont documentées pour être relancées par quelqu'un d'autre.
-   6\. Le passage de MongoDB à PostgreSQL est justifié : ce qui va dans chaque base, et pourquoi.

## Livrables

5 à rendre

1.  1\. Une fiche d'évaluation des sources (\`EVALUATION\_SOURCES.md\`).
2.  2\. Le service MongoDB dans le \`docker-compose.yml\` du projet.
3.  3\. Un notebook \`01\_ingestion.ipynb\`
4.  4\. Un fichier \`REQUETES..md'
5.  5\. Une table PostgreSQL \`avis\` alimentée depuis MongoDB, et le script qui l'alimente.

## Tâches