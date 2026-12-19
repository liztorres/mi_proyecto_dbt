-- Une cada commit con los datos de su rama y de su repositorio

with commits as (
    select * from {{ ref('stg_github__commits') }}
),

branches as (
    select * from {{ ref('stg_github__branches') }}
),

repositories as (
    select * from {{ ref('stg_github__repositories') }}
),

joined as (
    select
        commits.commit_sha,
        commits.commit_message,
        commits.committed_at,
        commits.parent_count,
        commits.parent_count > 1 as is_merge,
        commits.comment_count,
        commits.is_verified,

        commits.author_login,
        commits.author_name,
        commits.author_email,
        commits.author_type,

        commits.branch_name,
        branches.is_protected as branch_is_protected,
        commits.branch_name = repositories.default_branch as is_default_branch,

        commits.repository_full_name,
        repositories.language as repository_language,
        repositories.license_name as repository_license,
        repositories.stargazers_count as repository_stars,
        repositories.forks_count as repository_forks

    from commits
    left join branches
        on commits.branch_name = branches.branch_name
        and commits.repository_full_name = branches.repository_full_name
    left join repositories
        on commits.repository_full_name = repositories.repository_full_name
)

select * from joined
