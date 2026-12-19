with source as (
    select * from {{ source('github', 'commits') }}
),

renamed as (
    select
        sha as commit_sha,
        repository as repository_full_name,
        branch as branch_name,
        created_at as committed_at,

        -- datos que vienen dentro del JSON "commit"
        json_extract_string("commit", '$.message') as commit_message,
        json_extract_string("commit", '$.author.name') as author_name,
        json_extract_string("commit", '$.author.email') as author_email,
        cast(json_extract("commit", '$.comment_count') as integer) as comment_count,
        cast(json_extract("commit", '$.verification.verified') as boolean) as is_verified,

        -- datos que vienen dentro del JSON "author" (cuenta de GitHub)
        json_extract_string(author, '$.login') as author_login,
        json_extract_string(author, '$.type') as author_type,

        -- cantidad de commits padre (mas de 1 = merge)
        json_array_length(parents) as parent_count,

        _airbyte_extracted_at as loaded_at
    from source
)

select * from renamed
