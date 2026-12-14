# Données : MovieLens 32M

Les données ne sont pas incluses dans le dépôt (trop volumineuses). Il faut les télécharger.

## Source

- Page officielle : https://grouplens.org/datasets/movielens/32m/
- Téléchargement direct : https://files.grouplens.org/datasets/movielens/ml-32m.zip (239 Mo)
- README officiel (licence et détails) : https://files.grouplens.org/datasets/movielens/ml-32m-README.html

## Contenu

32 millions de notes et 2 millions de tags, sur 87 585 films et 200 948 utilisateurs. Données collectées en 10/2023, publiées en 05/2024.

| Fichier | Contenu |
|---|---|
| `ratings.csv` | `userId, movieId, rating, timestamp` (utilisé par ALS) |
| `movies.csv` | `movieId, title, genres` (pour afficher les titres) |
| `tags.csv` | `userId, movieId, tag, timestamp` |
| `links.csv` | `movieId, imdbId, tmdbId` |

## Installation

Depuis la racine du projet :

```bash
mkdir -p data && cd data
wget https://files.grouplens.org/datasets/movielens/ml-32m.zip
unzip ml-32m.zip
```

Résultat attendu : `data/ml-32m/ratings.csv`, etc.

## Licence

Avant toute utilisation, lire le README officiel : les conditions d'utilisation de MovieLens y sont précisées, et la redistribution publique n'est généralement pas autorisée. C'est une raison de plus pour ne pas pousser les données sur GitHub.