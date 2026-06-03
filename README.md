# Olist Customer Segmentation — Projet MLOps

[![CI/CD Pipeline](https://github.com/Diangual/olist/actions/workflows/ci.yml/badge.svg)](https://github.com/Diangual/olist/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> Segmentation des clients de la marketplace brésilienne **Olist** (méthode RFM +
> clustering), industrialisée via une chaîne MLOps complète (DVC, MLflow, API
> FastAPI, Docker, CI/CD GitHub Actions).
>



## 🎯 Objectif

Regrouper les ~95 000 clients Olist en segments homogènes et **actionnables**
(marketing : ciblage, fidélisation, réactivation), puis rendre le modèle
**reproductible, testé, conteneurisé et déployable**.

## 🗂️ Données

Dataset public **Olist** : 9 tables (commandes, clients, paiements, avis,
produits, vendeurs, géolocalisation…). On en dérive une **table RFM par client** :

| Variable | Définition |
|||
| **R**écence | jours depuis la dernière commande (réf. : lendemain de la dernière commande, `2018-09-04`) |
| **F**réquence | nombre de commandes uniques |
| **M**ontant | somme des paiements |

> Les données brutes (`archive/`) ne sont **pas** versionnées dans Git (volumineuses) :
> elles sont gérées par **DVC**.

## 🧠 Modèle retenu

**KMeans (k=5) sur RFM `log1p` + standardisé.** Le choix n'est pas celui de la
meilleure silhouette « brute » mais celui de la **segmentation la plus
équilibrée, interprétable et déployable** — voir [DECISIONS.md](DECISIONS.md)
pour la justification chiffrée (la silhouette seule favorisait des clusterings
dégénérés à 99 % dans un seul groupe).

## 🏗️ Architecture MLOps

```
 Données Olist ──DVC──▶ Feature engineering (RFM) ──▶ Clustering (MLflow tracking)
                                                              │
                                                       Modèle final (.pkl)
                                                              │
                                                  API FastAPI (/predict)
                                                              │
                                                   Docker  ──▶ CI/CD (GitHub Actions)
```

| Brique | Outil | À quoi ça sert |
||||
| Reproductibilité données/pipeline | **DVC** | versionne données & étapes ; `dvc repro` rejoue tout le pipeline |
| Suivi d'expériences | **MLflow** (backend SQLite) | compare les runs (params, métriques, artefacts) — 16 runs ici |
| Service de prédiction | **FastAPI** + **Uvicorn** | expose le modèle en REST avec Swagger auto sur `/docs` |
| Conteneurisation | **Docker** / **docker-compose** | empaquette l'app de façon portable et reproductible |
| Intégration continue | **GitHub Actions** | lint + tests + build à chaque push/PR |
| Qualité de code | **black**, **flake8** | format automatique + respect PEP 8 |
| Tests | **pytest** | tests unitaires & d'intégration |
| ML / data | **scikit-learn**, **pandas**, **numpy** | clustering, manipulation de données |

## 📁 Structure du dépôt

```
olist-segmentation-mlops/
├── .github/workflows/ci.yml      # CI/CD (lint, test, build Docker)
├── docker/Dockerfile             # image de l'API
├── docker-compose.yml            # API + serveur MLflow (bonus)
├── notebooks/                    # EDA, RFM, modélisation
│   ├── 03_modelling_agglomerative.ipynb
│   └── 04_modelling_kmeans_log.ipynb
├── src/                          # code Python (preprocessing, features, train, predict)
├── api/                          # API FastAPI (main.py)
├── tests/                        # tests Pytest
├── data/processed/               # table RFM (générée, non versionnée)
├── models/                       # modèles sérialisés (non versionnés)
├── requirements.txt              # dépendances runtime
├── requirements-dev.txt          # + outils dev/CI
├── DECISIONS.md                  # journal des décisions
└── README.md
```