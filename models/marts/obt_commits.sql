-- One Big Table: un registro por commit en cada rama, con todo su contexto

with commits as (
    select * from {{ ref('int_github__commits_enriched') }}
)

select
    commit_sha,
    commit_message,
    committed_at,
    is_merge,
    parent_count,
    comment_count,
    is_verified,

    cast(committed_at as date) as commit_date,
    year(committed_at) as commit_year,
    month(committed_at) as commit_month,

    author_login,
    author_name,
    author_email,
    author_type,

    branch_name,
    branch_is_protected,
    is_default_branch,

    repository_full_name,
    repository_language,
    repository_license,
    repository_stars,
    repository_forks

from commits
