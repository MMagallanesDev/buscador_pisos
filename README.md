# Buscador de pisos en Badajoz

Reúne en una sola página los pisos en alquiler y venta de Badajoz capital publicados en
**Fotocasa**, **Habitaclia** y **pisos.com**, agrupa los anuncios repetidos entre plataformas
y enlaza siempre al anuncio original.

## Cómo funciona

- `scraper/`: script en Python que lee los listados de cada portal y escribe `docs/data/pisos.json`.
- `.github/workflows/recolectar.yml`: lo ejecuta GitHub Actions a las 7:00, 14:00 y 20:00
  (hora de Badajoz) y guarda el JSON en el repositorio. También se puede lanzar a mano desde
  la pestaña *Actions* → *Recolectar anuncios* → *Run workflow*.
- `docs/index.html`: página estática que se publica con GitHub Pages (rama `main`, carpeta `/docs`).
  Los favoritos y descartados se guardan en el navegador de cada dispositivo.

## Duplicados

Dos anuncios se consideran el mismo piso si comparten identificador (Fotocasa y Habitaclia
publican el mismo inventario) o si son de distintas plataformas y coinciden en operación,
habitaciones, precio (±3 %), superficie (±8 %) y están a menos de 400 m.

## Ejecutar en local

```bash
pip install -r scraper/requirements.txt
python -m scraper.main
cd docs && python -m http.server
```
