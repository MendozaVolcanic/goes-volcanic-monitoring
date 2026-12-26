---
title: GOES Volcanic Monitor Chile
emoji: 🌋
colorFrom: red
colorTo: yellow
sdk: docker
app_port: 7860
pinned: true
short_description: Monitoreo volcanico NRT con GOES-19 para SERNAGEOMIN
---

# GOES Volcanic Monitoring - Chile

[![Hugging Face Space](https://huggingface.co/datasets/huggingface/badges/resolve/main/open-in-hf-spaces-sm-dark.svg)](https://mendozavolcanic-goes-volcanic-monitoring.hf.space)

> El YAML al inicio de este README es metadata para [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-config-reference), donde corre el deploy. GitHub lo muestra como texto arriba y es normal.

Dashboard de monitoreo volcánico en tiempo casi-real usando imágenes del satélite geoestacionario **GOES-19** (GOES-East).

**Demo pública:** 🤗 https://mendozavolcanic-goes-volcanic-monitoring.hf.space

> **Nota histórica:** hasta jun-2026 hubo un mirror en Streamlit Cloud (`goesvolcanic.streamlit.app`). Se abandonó por inestabilidad (sleep ~6 h, `KeyError` intermitentes con Python 3.14) y **ya no se actualiza**. Hugging Face Spaces es hoy el único deploy oficial.

Genera productos **Ash RGB**, **detección de ceniza** (BTD split-window) y **SO2** para los **44 volcanes activos de Chile** monitoreados por SERNAGEOMIN.

## Productos

| Producto | Método | Bandas ABI | Funciona |
|----------|--------|-----------|----------|
| **Ash RGB** | Composite RAMMB/CIRA | B11, B13, B14, B15 | Día y noche |
| **Detección de ceniza** | BTD split-window (11,2 − 12,3 µm < −1 K) | B14, B15 | Día y noche |
| **Indicador SO2** | BT 8,4 − 11,2 µm < −3 K. No confirma gas: el suelo seco y la nube también lo cumplen | B11, B14 | Día y noche |
| **SO2 RGB** | Receta JMA, imagen de RAMMB/CIRA. El verde solo suele ser nube baja | B9, B10, B11, B13 | Día y noche |
| **Hot spots** | Producto FDCF L2 de NOAA, ya procesado | Las del producto | Día y noche |
| **Altura y carga de ceniza** | VOLCAT (SSEC/CIMSS), imagen; llega 30 a 50 min después del scan | Las del producto | Día y noche |
| **Calor nocturno en el cráter** | Potencia radiativa a 3,9 µm, sobre unos 10 MW | B7, B14 | Sólo de noche |
| **GeoColor** | Imagen de RAMMB/CIRA; 0,5 km propio en los 8 prioritarios | Multibanda | Color casi real de día, infrarrojo de noche |

## Fuente de datos

- **Satélite**: GOES-19 (GOES-East, 75.0°W) - cubre toda Sudamérica
- **Datos**: imágenes de RAMMB/CIRA Slider, bandas crudas y FDCF desde AWS S3 `noaa-goes19`, y VOLCAT de SSEC/CIMSS. Todo gratuito y sin credenciales
- **Cadencia**: Full Disk cada 10 minutos, resolución 2 km IR
- **Latencia**: depende de la fuente. Las imágenes de RAMMB aparecieron entre 15 y 25 min después del inicio del scan (una medición, 25-12-2026); VOLCAT llega a los 30 a 50 min. Cada panel muestra la edad real

## Instalación

```bash
git clone https://github.com/MendozaVolcanic/goes-volcanic-monitoring.git
cd goes-volcanic-monitoring
pip install -r requirements.txt
```

Para correr las pruebas hace falta además `pip install pytest`; no viene en `requirements.txt`.

## Uso rápido

```python
from src.fetch.goes_s3 import download_volcanic_bands, open_band
from src.process.brightness_temp import rad_to_bt
from src.process.ash_rgb import generate_ash_rgb
from datetime import datetime, timezone

# Descargar bandas volcánicas
dt = datetime(2026, 4, 5, 18, 0, tzinfo=timezone.utc)
bands = download_volcanic_bands(dt)

# Convertir a temperatura de brillo
bt11 = rad_to_bt(open_band(bands[11]))
bt13 = rad_to_bt(open_band(bands[13]))
bt14 = rad_to_bt(open_band(bands[14]))
bt15 = rad_to_bt(open_band(bands[15]))

# Generar Ash RGB
rgb = generate_ash_rgb(bt11, bt13, bt14, bt15)
```

## Dashboard

**Versión pública:** Hugging Face Spaces: https://mendozavolcanic-goes-volcanic-monitoring.hf.space

Para correr localmente:

```bash
streamlit run dashboard/app.py
```

## Estructura

```
src/
├── config.py              # Configuración centralizada
├── volcanos.py            # Catálogo 44 volcanes chilenos
├── fetch/
│   └── goes_s3.py         # Descarga desde AWS S3
└── process/
    ├── brightness_temp.py # Radiancias → temperatura de brillo
    ├── ash_rgb.py         # Composite Ash RGB (RAMMB/CIRA)
    ├── ash_detection.py   # Detección ceniza BTD split-window
    └── geo.py             # Geolocalización y recorte
dashboard/
└── app.py                 # Streamlit dashboard
```

## Complementariedad con VRP Chile

| | VRP Chile | GOES Dashboard |
|---|---|---|
| Satélite | MODIS/VIIRS (polar) | GOES-19 (geoestacionario) |
| Resolución | 375m - 1km | 2km |
| Cadencia | ~6 horas | **10 minutos** |
| Detecta | Anomalías térmicas (lava, fumarolas) | **Plumas de ceniza y SO2** |

## Deploy en servidor SERNAGEOMIN (alternativa al Space público)

Para verlo en la red interna sin depender de Hugging Face:

📄 **[`docs/DEPLOY_LOCALHOST.md`](docs/DEPLOY_LOCALHOST.md)**

Setup automatizado en Windows (PowerShell):
```powershell
# Como administrador (si vas a registrar el servicio Windows)
.\scripts\setup_localhost.ps1 -InstallService
```

## Referencias

- Prata, A.J. (1989). *Observations of volcanic ash clouds in the 10-12 µm window using AVHRR/2 data*. Int. J. Remote Sensing, 10(4-5), 751-761. https://doi.org/10.1080/01431168908903916
- Pavolonis, M.J., Heidinger, A.K., Sieglaff, J. (2013). *Automated retrievals of volcanic ash and dust cloud properties from upwelling infrared measurements*. JGR Atmospheres, 118(3), 1436-1458. https://doi.org/10.1002/jgrd.50173
- Schmit, T.J. et al. (2017). *A Closer Look at the ABI on the GOES-R Series*. BAMS, 98(4), 681-698. https://doi.org/10.1175/BAMS-D-15-00230.1
- Miller, S.D. et al. (2016). *A Sight for Sore Eyes: The Return of True Color to Geostationary Satellites* (GeoColor). BAMS, 97(10), 1803-1816. https://doi.org/10.1175/BAMS-D-15-00154.1
- GOES-R ATBD Volcanic Ash v3.0 (NOAA/NESDIS)
- RAMMB/CIRA Ash RGB Quick Guide

## Licencia

[Apache-2.0](LICENSE): código libre. Puedes usarlo, modificarlo y redistribuirlo (incluso comercialmente) manteniendo la atribución y el aviso de licencia. Los datos satelitales consumidos (NOAA GOES) son de dominio público; los productos VOLCAT/SSEC requieren atribución a SSEC/CIMSS (Univ. Wisconsin-Madison).
