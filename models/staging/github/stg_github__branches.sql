with source as (
    select * from {{ source('github', 'branches') }}
),

renamed as (
    select
        name as branch_name,
        repository as repository_full_name,
        protected as is_protected,
        json_extract_string("commit", '$.sha') as last_commit_sha,
        _airbyte_extracted_at as loaded_at
    from source
)

select * from renamed
