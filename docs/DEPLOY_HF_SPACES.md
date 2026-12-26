# Publicar en Hugging Face Spaces

Hugging Face Spaces (HF) es el **único** lugar donde se publica la app:
<https://mendozavolcanic-goes-volcanic-monitoring.hf.space>. Streamlit Cloud se abandonó
en junio de 2026 y su dirección antigua ya no se actualiza.

**Subir cambios a GitHub no publica la app.** Hay que correr el script de abajo.

## Publicar una versión

Necesitas un token de HF con permiso de escritura
(<https://huggingface.co/settings/tokens>). Déjalo en la variable de entorno `HF_TOKEN`;
nunca en un archivo del repositorio.

1. Deja `main` al día y **sin cambios sin guardar**: al terminar, el script vuelve a
   `main` con `git checkout main -f`, que los borra.

   ```bash
   git checkout main
   git pull
   git status --short   # no debe mostrar nada
   ```

2. Corre el script desde Git Bash, en la carpeta del repositorio:

   ```bash
   bash scripts/deploy_hf.sh
   ```

3. Mira la construcción en
   <https://huggingface.co/spaces/mendozavolcanic/goes-volcanic-monitoring>.

4. Abre la app, recarga la página y comprueba que el cartel 🔖 de la barra lateral diga
   `build-<fecha>-<commit>` con el commit que publicaste. Si no cambia, tu navegador
   sigue con la versión anterior.

## Qué hace el script y por qué

- **No uses `git push hf main`**: HF rechaza archivos de más de 10 MB, también los que
  están en la historia (hay PDF grandes). El script arma una rama temporal sin historia,
  con sólo lo necesario, y la sube.
- Escribe la versión en el cartel de la barra lateral.
- Al terminar, o si falla, vuelve a `main` y borra la rama temporal.

Si la app necesita un archivo nuevo fuera de `dashboard/`, `src/` o `tests/`, hay que
agregarlo a la lista `git add` de `scripts/deploy_hf.sh`.

## Datos que se actualizan solos

La copia publicada es una foto. Los datos que cambian se leen de afuera, así que no
requieren publicar de nuevo: la serie de FRP y la de calor nocturno se bajan de `main`,
y las imágenes de 0,5 km, de las publicaciones (releases) de GitHub.

## Configuración del Space

- Tipo Docker, con el `Dockerfile` del repositorio (Python 3.12, puerto 7860).
- El encabezado YAML del `README.md` es la configuración que lee HF: no lo borres.
- Licencia Apache-2.0.
- El plan gratuito se duerme tras unas 48 h sin visitas y despierta con la primera. El
  flujo `keepalive_hf.yml` lo visita cada 6 h.

## Si algo falla

| Síntoma | Qué revisar |
|---|---|
| `HF_TOKEN no seteado` | Falta la variable de entorno en esa ventana |
| `403 Forbidden` al subir | El token venció o no tiene permiso de escritura |
| La construcción falla con `ModuleNotFoundError` | Falta el paquete en `requirements.txt` |
| Construye, pero la app no abre | Pestaña **Logs** del Space |
| La app no encuentra un archivo | No está en la lista `git add` del script |
