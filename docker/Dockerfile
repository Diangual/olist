# Image de l'API de segmentation Olist (FastAPI + modèle KMeans).
# Build depuis la RACINE du repo :  docker build -f docker/Dockerfile -t olist-api .
FROM python:3.11-slim

# Sorties non bufferisées + pas de .pyc
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dépendances d'abord (couche mise en cache tant que requirements.txt ne change pas).
# Pas besoin de gcc : pandas/scikit-learn/numpy sont distribués en wheels.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Code applicatif.
# NB : les modèles sérialisés (models/) ne sont PAS copiés dans l'image ; ils sont
# montés au runtime (voir docker-compose.yml) ou récupérés via MLflow, pour garder
# l'image légère et découpler le code du modèle.
COPY src/ ./src/
COPY api/ ./api/

# Utilisateur non-root (bonne pratique sécurité)
RUN useradd --create-home --uid 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Vérifie que l'API répond (endpoint /health)
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
