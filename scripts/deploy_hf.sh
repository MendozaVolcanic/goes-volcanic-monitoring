#!/bin/bash
# Deploy a Hugging Face Spaces (mirror de Streamlit Cloud).
#
# HF rechaza archivos >10MB (PDFs grandes en docs/) y archivos en commits
# pasados de la historia del branch. Por eso usamos ORPHAN branch
# (sin historia) con solo los archivos esenciales.
#
# Tambien: `.dockerignore` con `*.txt` excluiria requirements.txt y
# runtime.txt. Asegurate que solo matchee patterns especificos como
# `logs-mendozavolcanic-*.txt`.
#
# Uso:
#   export HF_TOKEN="hf_..."        # generar en https://huggingface.co/settings/tokens
#   bash scripts/deploy_hf.sh
#
# No toca tu carpeta de trabajo: arma el snapshot en un worktree temporal desde
# origin/main. Se niega a desplegar si hay cambios sin commit o si el main local
# no es igual a origin/main: lo que se publica es siempre lo que esta en GitHub.
#
# HF_PUSH_URL (opcional): otro destino, para probar con un repo de juguete.

set -euo pipefail

if [ -z "${HF_TOKEN:-}" ]; then
    echo "ERROR: HF_TOKEN no seteado."
    echo "Generalo en https://huggingface.co/settings/tokens (type Write) y:"
    echo "  export HF_TOKEN='hf_...'"
    exit 1
fi

HF_SPACE="mendozavolcanic/goes-volcanic-monitoring"
PUSH_URL="${HF_PUSH_URL:-https://mendozavolcanic:${HF_TOKEN}@huggingface.co/spaces/${HF_SPACE}}"
TEMP_BRANCH="hf-deploy-$(date +%s)-$$"

cd "$(git rev-parse --show-toplevel)"

# Guarda 1: arbol sucio. Antes el script volvia a main con `checkout -f` y los
# cambios sin commit se perdian, tambien si el push fallaba.
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "ERROR: hay cambios sin commit. Commitea (o guarda) y vuelve a correr:"
    git status --short --untracked-files=no
    exit 1
fi

# Guarda 2: main local distinto del remoto. Se desplegaba el main local sin
# mirar si estaba atrasado o traia commits que nadie habia subido.
echo "==> Comparando main con origin/main..."
git fetch --quiet origin main
REMOTO="$(git rev-parse refs/remotes/origin/main)"
LOCAL="$(git rev-parse --verify --quiet refs/heads/main || echo ninguno)"
if [ "$LOCAL" != "$REMOTO" ]; then
    echo "ERROR: main local ($LOCAL) no es igual a origin/main ($REMOTO)."
    echo "Actualiza main (git pull --ff-only) o sube lo que falta, y repite."
    exit 1
fi

# Limpieza garantizada: borra el worktree y la rama temporal pase lo que pase
# (token, red, rechazo, rate-limit). (fix audit jun 2026)
RAIZ="$PWD"
TMP_DIR="$(mktemp -d)"
cleanup() {
    cd "$RAIZ"
    git worktree remove --force "$TMP_DIR/hf" 2>/dev/null || true
    rm -rf "$TMP_DIR"
    git worktree prune
    git branch -D "$TEMP_BRANCH" >/dev/null 2>&1 || true
}
trap cleanup EXIT

# SHA real del commit que estamos deployando (en el orphan HEAD es unborn y
# git rev-parse falla).
BUILD_TAG="build-$(date -u +%Y%m%d-%H%M)-$(git rev-parse --short "$REMOTO")"

echo "==> Armando ORPHAN branch $TEMP_BRANCH en un worktree temporal (sin historia, evita rechazo HF por PDFs en commits viejos)..."
git worktree add --quiet --detach "$TMP_DIR/hf" "$REMOTO"
cd "$TMP_DIR/hf"
git checkout --quiet --orphan "$TEMP_BRANCH"

# Inyectar el build real en el cartel del sidebar (BUILD_SHA en dashboard/app.py)
# para que el usuario VEA en que build esta y confirme que un hard-refresh lo
# actualizo (clave para el bug "Failed to fetch dynamically imported module" =
# frontend viejo cacheado). El sed toca el worktree temporal -> queda en el
# commit deployado y nunca en main. (jun 2026)
sed -i "s|^    BUILD_SHA = \".*\"|    BUILD_SHA = \"${BUILD_TAG}\"|" dashboard/app.py
echo "==> BUILD_SHA -> ${BUILD_TAG}"

echo "==> Limpiando staging (todo desaged)..."
git rm -rf --cached . >/dev/null 2>&1 || true

echo "==> Agregando SOLO archivos esenciales para el Space..."
git add \
    Dockerfile \
    .dockerignore \
    .streamlit/config.toml \
    requirements.txt \
    requirements_actions.txt \
    runtime.txt \
    .python-version \
    pyproject.toml \
    README.md \
    dashboard/ \
    src/ \
    tests/ \
    data/frp_timeline.json \
    data/calor_nocturno.json \
    scripts/build_hires_cache.py \
    scripts/build_animation_cache.py \
    scripts/build_backfill.py \
    scripts/build_frp_timeline.py

echo "==> Commit snapshot..."
git commit -m "HF Spaces deploy $(date -u +%Y-%m-%dT%H:%M:%SZ)" --quiet

echo "==> Force push a HF Space ($HF_SPACE)..."
git push "$PUSH_URL" "${TEMP_BRANCH}:main" --force
# (el trap cleanup EXIT borra el worktree y la rama temporal)

echo ""
echo "DONE. Build en https://huggingface.co/spaces/${HF_SPACE}"
echo "App en https://mendozavolcanic-goes-volcanic-monitoring.hf.space"
echo ""
echo "Monitorear con:"
echo "  curl -s -H \"Authorization: Bearer \$HF_TOKEN\" \\"
echo "    \"https://huggingface.co/api/spaces/${HF_SPACE}/runtime\" | python -m json.tool"
