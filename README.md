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

Staging e intermediate se crean como vistas y el mart como tabla.

## Cómo ejecutarlo

```
pip install -r requirements.txt
dbt debug
dbt build
dbt docs generate
dbt docs serve
```

El archivo `profiles.yml` no está en el repositorio. Hay un ejemplo en `profiles.example.yml`. El token de MotherDuck se lee de la variable de entorno `MOTHERDUCK_TOKEN`.
