with source as (
    select * from {{ source('pokeapi', 'pokemon') }}
),

renamed as (
    select
        id as pokemon_id,
        name as pokemon_name,
        height,
        weight,
        base_experience,
        _airbyte_extracted_at as loaded_at
    from source
)

select * from renamed
