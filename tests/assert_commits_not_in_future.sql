-- Ningun commit puede tener fecha posterior al momento de la carga.
-- Si devuelve filas, la fecha del commit esta mal.
-- Se deja un margen de un dia por las diferencias de zona horaria.

select
    commit_sha,
    branch_name,
    committed_at
from {{ ref('obt_commits') }}
where committed_at > current_timestamp + interval 1 day
