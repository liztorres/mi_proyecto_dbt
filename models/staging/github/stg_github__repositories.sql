with source as (
    select * from {{ source('github', 'repositories') }}
),

renamed as (
    select
        id as repository_id,
        full_name as repository_full_name,
        name as repository_name,
        description,
        language,
        json_extract_string(license, '$.name') as license_name,
        stargazers_count,
        forks_count,
        default_branch,
        created_at,
        _airbyte_extracted_at as loaded_at
    from source
)

select * from renamed
