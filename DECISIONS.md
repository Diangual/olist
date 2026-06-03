# DECISIONS.md — Journal des décisions

> Chaque décision importante du projet, avec sa justification. C'est notre
> support de référence pour la soutenance (questions croisées du prof).
> Format : **Décision / Pourquoi / Décidé par**.



## 30 mai 2026 — Définition des features RFM

**Décision.** Construire une table **RFM par client** à partir des tables
`orders`, `order_payments` et `customers` :
- **R**écence = nb de jours entre la dernière commande et la date de référence
  (= lendemain de la dernière commande du dataset : `2018-09-04`) ;
- **F**réquence = nombre de commandes uniques (`order_id` distincts) ;
- **M**ontant = somme des `payment_value` du client.

**Pourquoi.** RFM est le standard de la segmentation client : simple,
interprétable, directement actionnable en marketing.

**⚠️ Piège Olist contourné.** L'agrégation se fait sur **`customer_unique_id`**
et **non** sur `customer_id`. Dans Olist, `customer_id` est régénéré **à chaque
commande** ; agréger dessus aurait donné une fréquence ≈ 1 pour quasi tout le
monde et un RFM faux. On joint donc `orders → customers` pour récupérer le vrai
identifiant client.

**Choix annexes.** On exclut les commandes `canceled` / `unavailable` (sans
valeur métier). Résultat : **94 990 clients uniques**, dont **96,96 % n'ont
commandé qu'une seule fois** (caractéristique structurelle d'Olist).

**Décidé par.** Tous les 3.



## 1 juin 2026 — Backend de tracking MLflow : SQLite (et non file store)

**Décision.** Utiliser un backend **SQLite** (`sqlite:///mlflow.db`) pour MLflow,
au lieu du file store `./mlruns`.

**Pourquoi.** Les versions récentes de MLflow (3.13) **refusent par défaut** le
file store (`MlflowException: filesystem tracking backend ... in maintenance
mode`). SQLite est la voie recommandée, fonctionne en local comme dans le
conteneur `mlflow server`, et permet les requêtes `search_runs`.

**Décidé par.** Membre C (rencontré en exécutant les notebooks), validé par
Membre A (responsable MLflow).



## 2 juin 2026 — Modèle final : KMeans sur RFM log-transformé, k=5

**Décision.** Retenir **KMeans (k=5) sur RFM transformé en `log1p` + standardisé**
comme modèle de segmentation de production.

**Pourquoi — et c'est le cœur du projet : _une silhouette élevée ≠ une bonne
segmentation_.** En comparant 16 runs MLflow, on a découvert que les meilleurs
scores de silhouette correspondaient à des clusterings **dégénérés** :

| Modèle | Silhouette | Part du plus gros cluster | Verdict |
|||||
| Agglomerative `average` | **0.80** | **99,4 %** | dégénéré (inutilisable) |
| Agglomerative `complete` | 0.73 | 95,7 % | dégénéré |
| Agglomerative `single` | 0.71 | 96,8 % | dégénéré |
| Agglomerative `ward` | 0.34 | 53,5 % | équilibré ✅ |
| KMeans brut (k=4) | **0.49** | — | isole des outliers |
| **KMeans log1p (k=5)** | **0.36** | équilibré | **retenu ✅** |

- Les linkages à haute silhouette mettent **>95 % des clients dans un seul
  cluster** + des micro-paquets d'outliers → aucune valeur marketing.
- Le KMeans **brut** maximise la silhouette en isolant les très gros acheteurs ;
  le **`log1p`** écrase ces longues traînes et produit des segments
  **équilibrés** (à k=5 : `[34696, 29090, 16641, 11675, 2888]`), donc réellement
  actionnables, pour un coût modéré en silhouette.
- **k=5** offre la lecture marketing la plus claire (récents petits paniers /
  fidèles gros paniers / inactifs / etc.), conformément à l'arbitrage
  *interprétabilité > silhouette pure*.

**Pourquoi KMeans et pas Agglomerative / DBSCAN ?** Argument **MLOps décisif** :
KMeans expose `.predict()` et peut classer un **nouveau** client (essentiel pour
l'API temps réel). L'agglomératif n'a pas de prédiction native **et** ne passe
pas à l'échelle (O(n²) → on a dû échantillonner 5 000 clients juste pour le
comparer). DBSCAN ne sait pas non plus assigner proprement un nouveau point.

**Décidé par.** Tous les 3, après comparaison des runs MLflow.



## 3 juin 2026 — Architecture Docker / CI-CD (partie Membre C)

**Décision.** API conteneurisée (image `python:3.11-slim`), CI GitHub Actions en
2 jobs (**lint+test** puis **build Docker**), `docker-compose` (bonus) pour API +
serveur MLflow.

**Pourquoi / choix techniques et pièges contournés.**
- **Pas de `gcc` / `apt-get`** dans l'image : `pandas`/`scikit-learn`/`numpy`
  sont fournis en *wheels* → image plus légère et build plus rapide.
- **Le modèle n'est PAS copié dans l'image** : il est **monté en volume** au
  runtime (`./models:/app/models:ro`). On découple le code (versionné) du modèle
  (artefact), et on évite de reconstruire l'image à chaque réentraînement.
- **Utilisateur non-root** + `HEALTHCHECK` sur `/health` (bonnes pratiques).
- **CI : build Docker sans `push`** → pas de secrets de registre à gérer, pas de
  pollution. (« CD » au sens build automatique, pas déploiement distant.)
- **CI robuste avant que A/B livrent** : `pytest` **tolère « aucun test
  collecté » (exit 5)** sans masquer un vrai échec ; lint scopé via config.
- **`.gitattributes` (eol=lf)** : l'équipe est multi-OS et la CI tourne sur
  Ubuntu → éviter que des CRLF Windows ne cassent des scripts en conteneur Linux.
- **`api/main.py` est un placeholder `/health`** (le Membre B livre la vraie API)
  pour que l'image build et que la CI soit verte dès maintenant.

**Décidé par.** Membre C (validé par A et B).



## Décisions à compléter par l'équipe

- _Membre A_ — structure du pipeline DVC (`dvc.yaml`), stratégie de versionnement
  des données.
- _Membre B_ — schéma des endpoints de l'API, gestion des erreurs, monitoring de
  drift (optionnel).
