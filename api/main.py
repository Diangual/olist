"""API FastAPI — Olist Customer Segmentation.

PLACEHOLDER (Membre C) : squelette minimal pour que l'image Docker se
construise et que la CI soit verte. Le Membre B remplace ce fichier par la
vraie API (`/predict`, `/model/info`, chargement du modèle KMeans + scaler).
"""

from fastapi import FastAPI

app = FastAPI(
    title="Olist Customer Segmentation API",
    description="Segmentation RFM des clients Olist (placeholder).",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    """Liveness probe utilisée par Docker / la CI."""
    return {"status": "ok"}
