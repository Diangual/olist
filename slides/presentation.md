
marp: true
title: Olist Customer Segmentation — MLOps
paginate: true
theme: default
class: lead
footer: "Olist Segmentation — Projet MLOps — Juin 2026"


<!--
Présentation : Segmentation clients Olist (RFM + clustering) industrialisée MLOps.
Export PDF / PPTX :
  - VSCode : extension "Marp for VS Code" → "Export slide deck..."
  - CLI    : npx @marp-team/marp-cli slides/presentation.md --pdf
Cible : 25 slides max (ici 23). Chaque membre doit savoir présenter chaque slide.
-->

# Segmentation des clients **Olist**
## Un projet MLOps de bout en bout

RFM + Clustering → DVC · MLflow · FastAPI · Docker · CI/CD

**Équipe :** Membre A · Membre B · Membre C
Juin 2026



## 1. Contexte métier

- **Olist** : marketplace e-commerce brésilienne.
- Problème : tous les clients sont traités de la même façon.
- Objectif : **segmenter** les clients pour personnaliser
  ciblage, fidélisation et réactivation.
- Contrainte : un modèle **industrialisé** (reproductible, testé,
  déployable), pas juste un notebook.


## 2. Les données Olist

- **9 tables** liées : commandes, clients, paiements, avis, produits,
  vendeurs, catégories, géolocalisation.
- Période : 2016 → 2018.
- On en dérive une **table RFM par client**.

> Données volumineuses → **non versionnées dans Git**, gérées par **DVC**.



## 3. EDA — faits marquants

- **94 990** clients uniques.
- **96,96 %** des clients n'ont commandé **qu'une seule fois**
  → marché très transactionnel.
- Distributions de Fréquence/Montant **très asymétriques**
  (longues traînes : quelques très gros acheteurs).

➡️ Ces deux faits orientent tous les choix de modélisation.



## 4. Feature engineering — RFM

| Variable | Définition |
|||
| **R**écence | jours depuis la dernière commande |
| **F**réquence | nombre de commandes uniques |
| **M**ontant | somme des paiements |

⚠️ **Piège Olist** : `customer_id` change **à chaque commande**.
On agrège sur **`customer_unique_id`** (sinon Fréquence ≈ 1 partout).



## 5. Méthodologie de clustering

Comparaison de plusieurs familles, **chaque essai loggé dans MLflow** :

| Membre | Algorithmes | Runs |
||||
| A | KMeans (k=3..8) | 6 |
| B | DBSCAN + Gaussian Mixture | 4 |
| C | Agglomerative (linkages) + KMeans log | 6 |

**Total : 16 runs** comparés (params · métriques · artefacts).



## 6. ⚠️ Le piège de la silhouette

> Une silhouette élevée **ne signifie pas** une bonne segmentation.

| Modèle | Silhouette | Plus gros cluster |
||||
| Agglo `average` | **0.80** | **99,4 %** 😱 |
| Agglo `complete` | 0.73 | 95,7 % |
| Agglo `ward` | 0.34 | 53,5 % ✅ |

Les scores élevés = **clusters dégénérés** (tout dans un seul groupe).



## 7. Agglomerative — comparaison des linkages

- `average` / `single` / `complete` : **>95 %** des clients dans 1 cluster
  → inutilisable en marketing.
- **`ward`** : seul **équilibré** — ex. `[2677, 1441, 674, 158, 50]`.
- Mesure ajoutée : **part du plus gros cluster** pour objectiver l'équilibre.

> Limite : clustering hiérarchique en **O(n²)** → échantillon de 5 000 clients.



## 8. KMeans — brut vs log-transform

| k | Silhouette brut | Silhouette log1p |
||||
| 4 | 0.49 | 0.39 |
| 5 | 0.42 | 0.36 |

- **Brut** : silhouette plus haute… en isolant des outliers.
- **`log1p`** : écrase les longues traînes → clusters **équilibrés**
  (k=5 : `[34696, 29090, 16641, 11675, 2888]`).



## 9. Modèle final retenu

# **KMeans · log1p · k = 5**

Pourquoi, malgré une silhouette plus basse :
- Segments **équilibrés** et **interprétables** (actionnables marketing).
- **`.predict()`** → classe un **nouveau** client (clé pour l'API).
- **Scalable** (vs agglomératif O(n²)).

➡️ *Interprétabilité + déployabilité > silhouette pure.*



## 10. Lecture marketing des 5 segments

- **Fidèles gros paniers** — à choyer (programmes VIP).
- **Récents petits paniers** — à faire monter en gamme.
- **Occasionnels** — à stimuler (promotions ciblées).
- **Endormis** — à réactiver.
- **Inactifs anciens** — campagnes de win-back.

> Segmentation **directement exploitable** par le marketing.



## 11. MLflow — suivi des expériences

- **16 runs** comparés sur un même tableau de bord.
- Loggés : `algorithm`, `k`/`linkage`, `transform`,
  `silhouette`, `inertia`, **`biggest_cluster_share`**.
- Backend **SQLite** (le file store `./mlruns` est déprécié).

`mlflow ui --backend-store-uri sqlite:///mlflow.db`



## 12. Architecture MLOps

```
 Données ──DVC──▶ RFM ──▶ Clustering ──MLflow──▶ Modèle .pkl
                                                     │
                                          API FastAPI (/predict)
                                                     │
                                       Docker ──▶ CI/CD GitHub Actions
```

Chaîne complète : **reproductible → suivie → servie → testée → déployée**.



## 13. DVC — reproductibilité *(Membre A)*

- Versionne **données** et **étapes** du pipeline.
- `dvc repro` rejoue tout : preprocessing → features → train.
- Découple le **code** (Git) des **données** (stockage DVC).

> Réponse à « 6 mois de nouvelles données ? » → `dvc pull` → `dvc repro`.



## 14. API FastAPI *(Membre B)*

- Sert le modèle en **REST**, doc **Swagger** auto sur `/docs`.
- Endpoints :
  - `GET /health` → liveness ✅
  - `POST /predict` → segment d'un client (RFM)
  - `GET /model/info` → métadonnées (k, silhouette…)



## 15. Docker — conteneurisation *(Membre C)*

- Image **`python:3.11-slim`**, **utilisateur non-root**, `HEALTHCHECK`.
- **Pas de `gcc`** (wheels) → image légère.
- **Modèle monté en volume** (pas embarqué) → image découplée de l'artefact.
- `docker-compose` (bonus) : **API + serveur MLflow**.

✅ Testé : `docker run` → `GET /health` = **200**.



## 16. CI/CD — GitHub Actions *(Membre C)*

Sur chaque **push / pull request** :

1. **lint** — `black --check` + `flake8` (PEP 8)
2. **test** — `pytest`
3. **build** — image Docker (cache, sans push)

> Robuste : `pytest` tolère « aucun test » sans masquer un vrai échec.



## 17. Tests & qualité de code

- **pytest** : tests unitaires (preprocessing, features) + intégration (API).
- **black** : formatage automatique cohérent.
- **flake8** : respect PEP 8.
- Tout vérifié automatiquement par la **CI** (barrière avant merge).



## 18. 🧗 Difficultés & pièges contournés

- `customer_id` (par commande) → **`customer_unique_id`**.
- Silhouette trompeuse → métrique **équilibre des clusters**.
- Agglomératif **O(n²)** → échantillonnage 5 000.
- MLflow file store déprécié → **SQLite**.
- Collision pandas (`transform`) → `df["transform"]`.
- CRLF Windows / CI Linux → **`.gitattributes`** (`eol=lf`).



## 19. Maintenance & dérive (drift)

- Olist évolue → le modèle **vieillit**.
- **Réentraînement** recommandé : tous les **3 mois** (ou sur alerte drift).
- Pipeline : nouvelles données → `dvc repro` → nouveau modèle → image → déploiement.
- Monitoring de **drift** (bonus, Membre B) : Evidently.



## 20. Répartition du travail

| | Phase 1 (ML) | Phase 2 (MLOps) |
||||
| **A** | KMeans | DVC · MLflow · stabilité |
| **B** | DBSCAN · GMM | API · tests · monitoring |
| **C** | Agglo · KMeans log | Docker · CI/CD · README · slides |

ML **fait ensemble** d'abord → tout le monde maîtrise le cœur.



## 21. Utilisation de l'IA

- **Accélérateur** : squelettes (Dockerfile, workflow CI, structure notebooks),
  explication d'erreurs, premiers tests.
- ⚠️ Règle d'équipe : **chacun comprend et sait expliquer** chaque ligne.
- L'IA n'a **pas remplacé** la compréhension (vérifié en répétition croisée).



## 22. Leçons apprises

- **Les métriques se challengent** : la silhouette seule trompe.
- Connaître les **spécificités des données** (le piège `customer_id`).
- L'**industrialisation** demande autant de soin que le modèle.
- **Review + explication croisée** : tout le monde maîtrise tout.



## 23. Conclusion

- Segmentation **RFM + KMeans (k=5, log1p)**, équilibrée et **actionnable**.
- Chaîne **MLOps complète** : DVC · MLflow · FastAPI · Docker · CI/CD.
- Choix **justifiés et tracés** (`DECISIONS.md`).

# Merci — Questions ?
