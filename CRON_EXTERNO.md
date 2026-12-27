# Cron externo del panel GOES

## Por qué

GOES-19 entrega un disco completo cada 10 min y los flujos que alimentan el panel declaran
`cron: '*/10 * * * *'`. GitHub no los cumple en repos con poca actividad: del 18 al 20-dic-2026
(remoto, `gh api -X GET`) corrieron unas 5 veces al día cada uno, con huecos de 3 a 6 h. A las
06:14 UTC del 20-dic, el último FRP publicado era de las 01:49 (4,4 h) y la última animación de las
00:46, hasta que entró la de 06:05.

`goes.yml` no corre porque se apagó a propósito el 2026-05-15 (fallaba y su único producto,
`STATUS_NRT.md`, no tiene consumidor). Queda fuera de este reloj.

## Cómo funciona

`cron-job.org` dispara `reloj.yml` cada 10 min. `scripts/reloj_externo.py` revisa cuatro flujos y
lanza cada uno sólo si:

1. no tiene una corrida en curso o en espera (lanzar encima reemplazaría la que espera);
2. su última corrida, del origen que sea, empezó hace 8 min o más (55 min para `animation_cache`).

| Flujo | Producto | Intervalo |
|---|---|---|
| `frp_timeline.yml` | serie FRP intradía | 10 min |
| `calor_nocturno.yml` | calor nocturno en el cráter | 10 min |
| `hires_visible_cache.yml` | loops hi-res (release `hires-rolling`) | 10 min |
| `animation_cache.yml` | animaciones (release `animations-rolling`) | 60 min |

Cada flujo conserva su grupo de concurrencia y `cancel-in-progress: false`; el reloj tiene grupo
propio. Los `schedule` quedan de respaldo. El repo es público, así que los minutos de Actions no se
cobran; el reloj dura unos 15 s por llamada.

## Pasos que hace Nicolás (después de fusionar)

### 1. Token en GitHub

Abrir https://github.com/settings/personal-access-tokens/new

- Nombre: `goes-cron-externo`
- Vencimiento: 90 días (anotar la fecha en `REGISTRO_CREDENCIALES.md`)
- Resource owner: `MendozaVolcanic`
- Repository access: Only select repositories, sólo `goes-volcanic-monitoring`
- Permissions, Repository, **Actions: Read and write**. Nada más (Metadata: Read se agrega solo).

No reutilizar el token de Copernicus ni pegar este en un chat o archivo.

### 2. Trabajo en cron-job.org

- Título: `GOES reloj`
- URL: `https://api.github.com/repos/MendozaVolcanic/goes-volcanic-monitoring/actions/workflows/reloj.yml/dispatches`
- Horario: cada 10 min (Custom, `*/10 * * * *`)
- Advanced, método: `POST`
- Headers:
  - `Accept`: `application/vnd.github+json`
  - `Authorization`: `Bearer ` seguido del token
  - `X-GitHub-Api-Version`: `2022-11-28`
- Request body: `{"ref":"main"}`
- Notificaciones: activar el aviso cuando falla (así se nota si el token vence).

Guardar y apretar **Test run**: tiene que responder `204`.

## Verificar

```
gh run list -R MendozaVolcanic/goes-volcanic-monitoring -w reloj.yml -L 5
```

Cada corrida deja un aviso por flujo: lanzado u omitido, y por qué. Queda en rojo si no pudo consultar o
lanzar alguno; los demás se lanzan igual. Para probar sin lanzar:

```
gh workflow run reloj.yml -R MendozaVolcanic/goes-volcanic-monitoring -f solo_probar=true
```

## Si falla o vence el token

El panel vuelve a la demora de antes sin perder datos: siguen los `schedule` y el `--gap-fill`.
Para detenerlo, basta desactivar el trabajo en cron-job.org.
