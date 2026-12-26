# Documentación de GOES Volcanic Monitoring

Índice de `docs/`. Para saber qué hace hoy la app, parte por la guía de revisión y por
[`INTEGRATION.md`](../INTEGRATION.md).

## Vigente

| Documento | Para qué |
|---|---|
| [`GUIA_REVISION_DASHBOARD.md`](GUIA_REVISION_DASHBOARD.md) | Qué mirar en cada vista y qué no concluir. Para el turno |
| [`FICHA_SDA_GOES.md`](FICHA_SDA_GOES.md) | Ficha de transparencia algorítmica: reglas, umbrales y límites |
| [`DEPLOY_HF_SPACES.md`](DEPLOY_HF_SPACES.md) | Cómo se publica la app en Hugging Face |
| [`DEPLOY_LOCALHOST.md`](DEPLOY_LOCALHOST.md) | Cómo correrla en un servidor propio |
| [`01_GOES_ABI_bandas_volcanicas.md`](01_GOES_ABI_bandas_volcanicas.md) | Bandas, recetas de color y cómo leerlas |
| [`02_acceso_datos_AWS_S3.md`](02_acceso_datos_AWS_S3.md) | Cómo bajar datos de `noaa-goes19` |
| [`03_plataformas_web_GOES.md`](03_plataformas_web_GOES.md) | RAMMB, VOLCAT y RealEarth |
| [`SATELITES_COMPLEMENTARIOS.md`](SATELITES_COMPLEMENTARIOS.md) | Otros satélites evaluados |
| [`EMAIL_SSEC_sectores_chillan_villarrica.md`](EMAIL_SSEC_sectores_chillan_villarrica.md) | Borrador de solicitud de sectores a SSEC |
| [`own_volcat/`](own_volcat/README.md) | Altura propia, comparación con VOLCAT y todas las pruebas |
| [`paper/REGISTRO_PAPER.md`](paper/REGISTRO_PAPER.md) | Registro para el artículo |

## Histórico (se conserva, no describe la app de hoy)

| Documento | Qué lo reemplaza |
|---|---|
| [`04_librerias_python_GOES.md`](04_librerias_python_GOES.md) | `requirements.txt` y el README |
| [`ALTURA_COLUMNA_INVESTIGACION.md`](ALTURA_COLUMNA_INVESTIGACION.md) | La ficha SDA y `own_volcat/` |
| [`VOLCAT_LATENCIA_Y_ALTERNATIVAS.md`](VOLCAT_LATENCIA_Y_ALTERNATIVAS.md) | La ficha SDA. La demora de 30 a 50 min sigue vigente |
| [`altura_pluma/`](altura_pluma/README.md) | La ficha SDA y `own_volcat/` |
| `index.html` | El dashboard publicado |
| `superpowers/plans/` | Planes de agosto de 2026, ya ejecutados |

## Archivos PDF

- En `docs/`: guías de color de CIRA (`GOES_Ash_RGB.pdf`, `Quick_Guide_SO2_RGB.pdf`),
  algoritmo de ceniza (`ATBD_GOES-R_VolAsh_v3.0_July2012.pdf`), algoritmo de SO2
  (`Aviation_SO2_v1.0_no_color.pdf`) y guía de datos GOES-R para principiantes
  (`Version1.1_Beginners_Guide_to_GOES-R_Series_Data.pdf`).
- En `docs/manuales_pdf/`: algoritmo de altura de nube (ACHA), guía de ceniza de CIMSS,
  guía de usuario de productos L2 y otra copia de la guía SO2 RGB.
- En `docs/papers_links/`: artículos y [`LINKS.md`](papers_links/LINKS.md).

## De dónde salen los datos

| Fuente | Uso en la app |
|---|---|
| RAMMB/CIRA Slider | GeoColor, Ash RGB, SO2 RGB y BTD como imagen |
| AWS S3 `noaa-goes19` | Bandas crudas (Ash + BTD, altura propia, calor nocturno, GeoColor de 0,5 km), hot spots FDCF y altura de nube ACHA |
| VOLCAT, SSEC/CIMSS | Altura, carga, probabilidad y radio efectivo, como imagen |
| RealEarth, SSEC | Avisos de ceniza (VAA) |
| Open-Meteo (GFS) | Viento y perfil de temperatura |

Todas son gratuitas y sin cuenta. Las fuentes con cuenta o pago están en
[`fuentes/REGISTRO_PAGO.md`](fuentes/REGISTRO_PAGO.md).
