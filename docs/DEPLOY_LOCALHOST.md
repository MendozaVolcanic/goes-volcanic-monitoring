# Deploy localhost: Servidor Observatorio SERNAGEOMIN

Guía paso-a-paso para correr el dashboard en un servidor del observatorio
(Windows o Linux) sin depender de Hugging Face, que es donde está publicado hoy
(ver [`DEPLOY_HF_SPACES.md`](DEPLOY_HF_SPACES.md)). Sirve cuando:

- Se quiere controlar cuándo se reinicia la app.
- Se quiere abrirla desde la red interna. El servidor igual necesita internet para bajar
  los datos.
- Se quieren probar cambios antes de publicarlos.

## Requisitos

- **Python 3.12** (estable, recomendado por el proyecto: ver `runtime.txt`).
  - Windows: descargar de python.org, instalar con "Add to PATH".
  - Linux: `apt install python3.12 python3.12-venv` (Ubuntu/Debian) o equivalente.
- **Git** instalado.
- **~2 GB de espacio libre** (código + cache local de tiles RAMMB).
- **Internet outbound** (para acceder a S3 NOAA y RAMMB CIRA).
- **Puerto 8501 libre** (el que usa Streamlit por defecto).

## Setup en 6 pasos (Windows)

```powershell
# 1. Clonar el repo en C:\georiesgos\goes-volcanic-monitoring (o donde prefieras)
cd C:\georiesgos
git clone https://github.com/MendozaVolcanic/goes-volcanic-monitoring.git
cd goes-volcanic-monitoring

# 2. Crear entorno virtual aislado (recomendado)
py -3.12 -m venv .venv
.venv\Scripts\activate

# 3. Instalar dependencias (pytest no viene en requirements.txt y lo pide el paso 4)
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pytest

# 4. Verificar que los tests pasan
python -m pytest tests/ -q
# Demora varios minutos. La última línea no debe tener "failed" ni "error".

# 5. Correr el dashboard local
streamlit run dashboard/app.py

# 6. Abrir en navegador
# http://localhost:8501
```

## Setup en 6 pasos (Linux/macOS)

```bash
# 1. Clonar
cd /opt
git clone https://github.com/MendozaVolcanic/goes-volcanic-monitoring.git
cd goes-volcanic-monitoring

# 2. Entorno virtual
python3.12 -m venv .venv
source .venv/bin/activate

# 3. Dependencias (pytest es para el paso 4)
pip install --upgrade pip
pip install -r requirements.txt
pip install pytest

# 4. Tests
python -m pytest tests/ -q

# 5. Correr
streamlit run dashboard/app.py

# 6. Acceder desde otra máquina en la red interna:
# http://<ip-del-servidor>:8501
```

> El script `scripts/setup_localhost.ps1` no instala pytest: su paso de pruebas avisa
> que falló. Córrelo con `-SkipTests` o instala pytest en el entorno.

## Acceso desde otras máquinas del observatorio

Sin `--server.address`, Streamlit escucha en todas las interfaces de red. Para dejarlo
explícito:

```bash
streamlit run dashboard/app.py \
    --server.address=0.0.0.0 \
    --server.port=8501 \
    --server.headless=true
```

Después acceder desde otras máquinas a `http://<ip-del-servidor>:8501`.

> Verificar que el firewall permita TCP 8501 entrante. La app no pide clave: cualquiera
> que llegue a ese puerto la ve. Para usarla sólo en el mismo equipo, pon
> `--server.address=127.0.0.1`.

## Mantener corriendo 24/7 (auto-arranque)

### Windows: NSSM (Non-Sucking Service Manager)

NSSM permite registrar Streamlit como servicio Windows que arranca con el
sistema y se reinicia si crashea.

```powershell
# 1. Bajar NSSM de https://nssm.cc/download
# 2. Descomprimir y mover nssm.exe a C:\Windows\System32\

# 3. Registrar el servicio (correr como administrador)
nssm install GoesDashboard
# En el GUI:
#   Path: C:\georiesgos\goes-volcanic-monitoring\.venv\Scripts\streamlit.exe
#   Startup directory: C:\georiesgos\goes-volcanic-monitoring
#   Arguments: run dashboard/app.py --server.address=0.0.0.0 --server.headless=true
# Pestaña "I/O":
#   Output (stdout): C:\georiesgos\logs\goes_stdout.log
#   Error (stderr):  C:\georiesgos\logs\goes_stderr.log

# 4. Iniciar
nssm start GoesDashboard

# 5. Verificar
sc query GoesDashboard
# Debería decir RUNNING

# Comandos utiles:
nssm restart GoesDashboard   # Reinicio (después de git pull)
nssm stop GoesDashboard
nssm remove GoesDashboard    # Desinstalar
```

### Linux: systemd unit

```ini
# /etc/systemd/system/goes-dashboard.service
[Unit]
Description=GOES Volcanic Monitoring Dashboard
After=network.target

[Service]
Type=simple
User=ovdas
WorkingDirectory=/opt/goes-volcanic-monitoring
Environment="PATH=/opt/goes-volcanic-monitoring/.venv/bin"
ExecStart=/opt/goes-volcanic-monitoring/.venv/bin/streamlit run dashboard/app.py \
    --server.address=0.0.0.0 \
    --server.headless=true
Restart=on-failure
RestartSec=10
StandardOutput=append:/var/log/goes-dashboard/stdout.log
StandardError=append:/var/log/goes-dashboard/stderr.log

[Install]
WantedBy=multi-user.target
```

```bash
sudo mkdir -p /var/log/goes-dashboard
sudo systemctl daemon-reload
sudo systemctl enable goes-dashboard
sudo systemctl start goes-dashboard
sudo systemctl status goes-dashboard   # verificar
```

## Actualizar el dashboard (workflow típico)

Cuando hay cambios nuevos en GitHub:

```bash
cd /opt/goes-volcanic-monitoring         # o C:\georiesgos\goes-volcanic-monitoring
git pull origin main
.venv/bin/pip install -r requirements.txt --upgrade   # Linux; en Windows: .venv\Scripts\pip.exe
sudo systemctl restart goes-dashboard    # Linux
nssm restart GoesDashboard               # Windows
```

> Streamlit detecta cambios en archivos automáticamente y refresca la
> página. El restart formal solo es necesario después de actualizar
> dependencias.

## Memoria de descargas

No hay nada que configurar. La app guarda en memoria lo que baja, con los tiempos de
`src/cache_ttl.py`, y lo comparte entre las sesiones abiertas. Al reiniciar se vacía.
La opción `client.caching` que aparecía aquí ya no existe en Streamlit. La configuración
del proyecto está en `.streamlit/config.toml`.

## Diferencias con Hugging Face

| Aspecto | Hugging Face (gratis) | Servidor propio |
|---|---|---|
| Disponibilidad | Se duerme tras unas 48 h sin visitas; hay un flujo que lo evita | Depende de quien administra el servidor |
| Demora del dato | La misma: la ponen NOAA, RAMMB y SSEC | La misma |
| Python | 3.12, por el `Dockerfile` | 3.12, instalado en el equipo |
| Acceso | Internet público con URL pública | LAN interna (o VPN) |
| Costo | $0 | El del servidor |
| Publicar | `bash scripts/deploy_hf.sh` | `git pull` y reiniciar |
| Workflows GitHub Actions | Funcionan igual | Funcionan igual (independientes del deploy) |

> Los GitHub Actions (animation_cache, hires_visible, etc.) corren en
> infraestructura de GitHub independientemente de dónde se hospede el
> dashboard. El servidor propio lee lo que generan igual que Hugging Face.

## Troubleshooting

### `KeyError: 'dashboard.style'` (race condition Python 3.14)
- **Causa**: usaste Python 3.14 que tiene bug en importlib.
- **Fix**: cambia a Python 3.12 (`pyenv install 3.12` o el equivalente).

### Streamlit no inicia: `address already in use`
- Otro proceso ya escucha en 8501. Cambia el puerto: `--server.port=8502`.
- O cierra el proceso anterior: Windows `netstat -ano | findstr 8501`,
  Linux `lsof -i :8501`.

### Slow first load
- El primer fetch de RAMMB tiles tarda 30-60s (descarga + cache).
- Después es rápido por cache de Streamlit.

### `ImportError` después de `git pull`
- Las dependencias cambiaron. Correr:
  `.venv/bin/pip install -r requirements.txt --upgrade`.

### Dashboard se cae después de 1 hora
- Probablemente es un fragment de auto-refresh con bug.
- Revisar logs: `journalctl -u goes-dashboard -n 100` (Linux) o el log de NSSM.

## Contacto

- Owner técnico del proyecto: Nicolás Mendoza (SERNAGEOMIN).
- Bugs/issues: GitHub https://github.com/MendozaVolcanic/goes-volcanic-monitoring/issues
