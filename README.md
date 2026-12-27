# Proyecto dbt - Clase 5

Proyecto dbt que transforma los datos que cargué con Airbyte en MotherDuck (base `airbyte_curso`).

## Fuentes

- **pokeapi:** tabla `pokemon`
- **github:** tablas `commits`, `branches` y `repositories` del repositorio PokeAPI/pokeapi

Las fuentes están definidas en `models/staging/_sources.yml`.

## Modelos

| Capa | Modelo | Qué hace |
| --- | --- | --- |
| Staging | `stg_pokeapi__pokemon` | Renombra las columnas del Pokémon |
| Staging | `stg_github__commits` | Renombra columnas y saca los datos del JSON del commit |
| Staging | `stg_github__branches` | Renombra las columnas de las ramas |
| Staging | `stg_github__repositories` | Renombra las columnas del repositorio |
| Intermediate | `int_github__commits_enriched` | Une cada commit con su rama y su repositorio |
| Mart | `obt_commits` | One Big Table con un registro por commit y rama |

Staging e intermediate se crean como vistas y el mart como tabla. Cada capa va a su propio esquema en MotherDuck: `main_staging`, `main_intermediate` y `main_marts`.

## Tests (Clase 6)

Los tests y la documentación están en los archivos `_stg_models.yml`, `_int_models.yml` y `_marts_models.yml`.

- **Tests genéricos:** `unique` y `not_null` en las claves de cada modelo, y un `relationships` entre los commits y el repositorio.
- **dbt-expectations:** rango de la altura del Pokémon, formato del SHA del commit (40 caracteres hexadecimales), unicidad de commit + rama y cantidad mínima de filas en `obt_commits`.
- **Tests singulares** (carpeta `tests/`):
  - `assert_pokemon_positive_stats`: altura y peso mayores a cero y experiencia no negativa.
  - `assert_commits_not_in_future`: ningún commit con fecha futura.

## Cómo ejecutarlo

```
pip install -r requirements.txt
dbt deps
dbt debug
dbt build
dbt docs generate
dbt docs serve
```

El archivo `profiles.yml` no está en el repositorio. Hay un ejemplo en `profiles.example.yml`. El token de MotherDuck se lee de la variable de entorno `MOTHERDUCK_TOKEN`.

## Orquestación con Prefect (Clase 7)

El archivo `flows/pipeline.py` tiene un flow de Prefect que:

1. Ejecuta los syncs de Airbyte (PokeAPI y GitHub → MotherDuck) usando la API de Airbyte.
2. Espera a que terminen y después ejecuta `dbt build`.

La configuración va en un archivo `.env` (hay un ejemplo en `.env.example`). El `.env` no se sube a GitHub porque tiene claves.

```
prefect server start
python flows/pipeline.py
```

Con `python flows/pipeline.py serve` el pipeline queda programado para correr todos los días a las 6:00.
