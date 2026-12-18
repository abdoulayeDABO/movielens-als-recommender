# Système de recommandation de films

Système de recommandation basé sur **Apache Spark MLlib (ALS)**, entraîné sur **MovieLens `ml-latest-small`**, suivi avec **MLflow** et exposé via une **API REST**.

## Objectif

Prédire les notes qu'un utilisateur donnerait à des films qu'il n'a pas encore vus, puis lui proposer les **Top N films** les plus pertinents.

## Principe

Le projet utilise le **filtrage collaboratif** : on remplit les cases vides de la matrice utilisateurs × films à partir des notes déjà connues.

Chaque utilisateur et chaque film sont décrits par un petit nombre de **facteurs latents**, appris par l'algorithme **ALS (Alternating Least Squares)**, qui alterne entre les utilisateurs et les films. Le score prédit pour un utilisateur `u` et un film `i` est le produit scalaire de leurs vecteurs :


```

score(u, i) = U[u] · V[i]

```

### Paramètres principaux d'ALS

| Paramètre | Rôle | Défaut |
|---|---|---|
| `rank` | Nombre de facteurs latents | 10 |
| `maxIter` | Nombre maximal d'itérations | 10 |
| `regParam` | Régularisation (limite le surapprentissage) | 1.0 |
| `numBlocks` | Nombre de blocs pour paralléliser le calcul | 10 |
| `implicitPrefs` | Feedback implicite (clics, vues) au lieu de notes | `false` |
| `alpha` | Confiance de base en mode implicite | 1.0 |
| `nonnegative` | Contraintes de positivité sur les facteurs | `false` |

> Les identifiants utilisateur et film doivent être des entiers.

### Points importants

- **Feedback explicite** : on utilise des notes de 0.5 à 5. Pour des clics ou des vues, on active `implicitPrefs=True`.
- **ALS-WR** : `regParam` est ajusté selon le nombre de notes par utilisateur ou par film.
- **Cold start** : un utilisateur ou un film absent de l'entraînement produit `NaN`. On utilise `coldStartStrategy="drop"` pour pouvoir calculer le RMSE.

## Pipeline

Tout le pipeline est dans le notebook `movielens-als.ipynb` :

1. **Chargement** des données `ml-latest-small`.
2. **Split** 80/20 en jeu d'entraînement/validation (`trainval`) et de test (`test`).
3. **Baseline** ALS avec des paramètres simples (run `als-baseline`).
4. **Validation croisée (3-fold)** pour chercher les meilleurs hyperparamètres : `rank`, `regParam`, `maxIter` (run `prod-cv-auto`).
5. **Évaluation** du meilleur modèle : RMSE sur `trainval`, en validation croisée et sur `test`.
6. **Export des facteurs** latents (`userFactors`, `itemFactors`) dans `factors.npz`.
7. **Enregistrement** des modèles dans le registre MLflow (`als_movies` pour le batch Spark et `als_movies_serving` pour l'API).

## Évaluation

Métrique : **RMSE** (plus bas = mieux), sur `ml-latest-small` (split 80/20).

| Run | Paramètres clés | Train RMSE | CV RMSE | Test RMSE |
|---|---|---|---|---|
| `als-baseline` | `rank=10`, `regParam=0.01`, `maxIter=5` | n/a | n/a | **1.07** |
| `prod-cv-auto` | Meilleurs paramètres CV | 0.71 | **0.90** | **0.88** |

**À retenir**

- La validation croisée fait passer le RMSE test de **1.07 à 0.88** (soit **-0.19 point, environ -18 %** d'erreur).
- Le modèle retenu (`prod-cv-auto`) limite le surapprentissage avec un écart train/test contenu à **0.17** et un RMSE de validation croisée de **0.90**.

## Suivi MLflow

Les runs sont regroupés dans l'expérience **`als-movies`**. Chaque entraînement logue ses paramètres, ses métriques et ses modèles. Les modèles sont enregistrés dans le **Model Registry** sous les noms `als_movies` (batch Spark) et `als_movies_serving` (API numpy).

![Modèles MLflow](screenshots/mlflow.png)

| Version | Run source | Description |
|---|---|---|
| v1 | `als-baseline` | Modèle de référence |
| v6 | `prod-cv-auto` | Modèle retenu après validation croisée (promu `current`) |

## Modèle de serving

Le modèle servi est un modèle MLflow `pyfunc` qui n'a **plus besoin de Spark** à l'inférence :

- il charge `factors.npz`, qui contient `user_ids`, `U`, `item_ids` et `V` ;
- pour un utilisateur, il calcule `V @ U[idx]` (le score de tous les films) puis garde les `k` meilleurs ;
- si l'utilisateur est inconnu (cold start), il renvoie une liste vide et l'API applique son fallback.

## API

L'API (dossier `app/`) charge le modèle enregistré dans MLflow et expose deux routes :

| Route | Description |
|---|---|
| `GET /health` | Vérifie que l'API est opérationnelle |
| `GET /recommend/{user_id}?k=5` | Renvoie les `k` films recommandés pour l'utilisateur |

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/recommend/12?k=5"

```

**Top 5 des recommandations pour l'utilisateur 12**

## Exécution

```bash
# 1. Lancer les services
docker compose up -d --build

# 2. Copier les données dans le conteneur Jupyter
docker cp data/ml-latest-small jupyterlab:/opt/workspace/data

# 3. Exécuter le notebook movielens-als.ipynb

# 4. Tester l'API
curl http://localhost:8000/health
curl "http://localhost:8000/recommend/12?k=5"

```

## Données

[MovieLens `ml-latest-small`](https://grouplens.org/datasets/movielens/) (GroupLens Research), usage recherche uniquement.

## Documentation

* [Spark MLlib : Collaborative Filtering](https://spark.apache.org/docs/latest/ml-collaborative-filtering.html)
* [API PySpark `ALS`](https://spark.apache.org/docs/latest/api/python/reference/api/pyspark.ml.recommendation.ALS.html)
* [MovieLens datasets](https://grouplens.org/datasets/movielens/)
* [Matrix Completion via Alternating Least Square (ALS)](https://stanford.edu/~rezab/classes/cme323/S15/notes/lec14.pdf)
* [MLflow](https://mlflow.org/docs/latest/ml/traditional-ml/sparkml/)

