# Buscador de pisos en Badajoz

Reúne en una sola página los pisos en alquiler y venta de Badajoz capital publicados en
**Fotocasa**, **Habitaclia**, **pisos.com**, **Solvia** y **yaencontre**, agrupa los anuncios repetidos entre plataformas
y enlaza siempre al anuncio original.

## Cómo funciona

- `scraper/`: script en Python que lee los listados de cada portal y escribe `docs/data/pisos.json`.
- `.github/workflows/recolectar.yml`: lo ejecuta GitHub Actions a las 7:00, 14:00 y 20:00
  (hora de Badajoz) y guarda el JSON en el repositorio. También se puede lanzar a mano desde
  la pestaña *Actions* → *Recolectar anuncios* → *Run workflow*.
- `docs/index.html`: página estática que se publica con GitHub Pages (rama `main`, carpeta `/docs`).
  Los favoritos y descartados se guardan en el navegador de cada dispositivo.

## Alertas por email

Algunos portales (yaencontre, y más adelante Idealista y Milanuncios) bloquean las peticiones
automáticas. Para ellos se crean búsquedas guardadas con aviso por email en un Gmail dedicado y
el recolector lee ese buzón por IMAP (`scraper/mailbox.py`).

- Cada correo se lee una sola vez: al terminar, y solo después de subir `pisos.json`, el
  workflow lo mueve a la etiqueta **Procesados** de Gmail. Los correos de portales que todavía
  no se leen se quedan en la bandeja de entrada.
- Los pisos ya cargados se conservan aunque se borre el correo, y caducan cuando llevan 60 días
  sin aparecer en ninguna alerta.

El buzón se configura con dos secrets del repositorio (*Settings → Secrets and variables →
Actions*): `EMAIL_USER` (la dirección) y `EMAIL_PASSWORD` (una contraseña de aplicación de
Google, no la contraseña de la cuenta).

## Duplicados

Dos anuncios se consideran el mismo piso si comparten identificador (Fotocasa y Habitaclia
publican el mismo inventario) o si son de distintas plataformas y coinciden en operación,
habitaciones, precio (±3 %), superficie (±8 %) y están a menos de 400 m.

## Pisos descartados

Las ventas con incidencias no se publican: se quitan al generar `pisos.json` buscando en el
título y la descripción de cada anuncio (`scraper/text.py`, función `find_issue`):

- **Ocupado**: "okupado", "okupa", "ocupado", "posible ocupación", "sin justo título".
- **Sin posesión**: "sin posesión", "no visitable", "no se puede visitar", "sin acceso al interior".
- **Proindiviso**: "proindiviso", "indivisa", "50 % de la propiedad".
- **Nuda propiedad** o usufructo.
- **Subasta o deuda**: "subasta", "cesión de remate", "NPL", "crédito hipotecario".
- **Con inquilino**: "actualmente alquilado", "inmueble alquilado", "con inquilinos", "renta antigua".

En Solvia también se descartan las viviendas con la etiqueta "En situación especial" (ocupadas
o sin posesión) y "En rentabilidad" (alquiladas).

También caen las copias directas de ese anuncio en otros portales. Cada ejecución indica en
el log cuántos anuncios se han descartado y por qué motivo.

## Ejecutar en local

```bash
pip install -r scraper/requirements.txt
python -m scraper.main
cd docs && python -m http.server
```
