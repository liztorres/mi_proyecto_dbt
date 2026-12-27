"""
Pipeline ELT orquestado con Prefect:
  1. Ejecuta las connections de Airbyte (PokeAPI y GitHub -> MotherDuck)
  2. Ejecuta dbt build (modelos + tests)

Uso:
  python flows/pipeline.py          -> ejecuta el pipeline una vez
  python flows/pipeline.py serve    -> deja el pipeline programado (todos los dias a las 6:00)
"""

import os
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv
from prefect import flow, task
from prefect_dbt import PrefectDbtRunner, PrefectDbtSettings

# Carga las variables del archivo .env (en la carpeta del proyecto)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

AIRBYTE_API_URL = os.getenv("AIRBYTE_API_URL", "http://localhost:8000/api/public/v1")
AIRBYTE_CLIENT_ID = os.getenv("AIRBYTE_CLIENT_ID")
AIRBYTE_CLIENT_SECRET = os.getenv("AIRBYTE_CLIENT_SECRET")
# IDs de las connections separados por coma (PokeAPI y GitHub)
AIRBYTE_CONNECTION_IDS = [
    c.strip() for c in os.getenv("AIRBYTE_CONNECTION_IDS", "").split(",") if c.strip()
]
DBT_PROJECT_DIR = os.getenv("DBT_PROJECT_DIR", str(PROJECT_ROOT))
DBT_PROFILES_DIR = os.getenv("DBT_PROFILES_DIR", str(Path.home() / ".dbt"))


def get_airbyte_token(client: httpx.Client) -> str:
    """Pide un token de acceso a Airbyte (dura 15 minutos)."""
    response = client.post(
        f"{AIRBYTE_API_URL}/applications/token",
        json={
            "client_id": AIRBYTE_CLIENT_ID,
            "client_secret": AIRBYTE_CLIENT_SECRET,
            "grant-type": "client_credentials",
        },
    )
    response.raise_for_status()
    return response.json()["access_token"]


@task(retries=2, retry_delay_seconds=60, log_prints=True)
def sync_airbyte(connection_id: str) -> int:
    """Inicia un sync de Airbyte y espera hasta que termine."""
    with httpx.Client(timeout=30) as client:
        headers = {"Authorization": f"Bearer {get_airbyte_token(client)}"}
        created = client.post(
            f"{AIRBYTE_API_URL}/jobs",
            json={"jobType": "sync", "connectionId": connection_id},
            headers=headers,
        )
        created.raise_for_status()
        job_id = created.json()["jobId"]
        print(f"Sync iniciado: connection {connection_id}, job {job_id}")

        while True:
            time.sleep(15)
            # Pido un token nuevo en cada consulta porque vencen a los 15 minutos
            headers = {"Authorization": f"Bearer {get_airbyte_token(client)}"}
            job = client.get(f"{AIRBYTE_API_URL}/jobs/{job_id}", headers=headers)
            job.raise_for_status()
            status = job.json()["status"]
            print(f"Job {job_id}: {status}")
            if status == "succeeded":
                return job_id
            if status in {"failed", "cancelled", "incomplete"}:
                raise RuntimeError(f"El sync de Airbyte termino con estado: {status}")


@task(retries=1, log_prints=True)
def build_dbt(select: str | None = None):
    """Ejecuta dbt build (modelos y tests en orden del DAG)."""
    settings = PrefectDbtSettings(
        project_dir=DBT_PROJECT_DIR,
        profiles_dir=DBT_PROFILES_DIR,
    )
    command = ["build"]
    if select:
        command += ["--select", select]
    PrefectDbtRunner(settings=settings).invoke(command)


@flow(name="ELT Pipeline Airbyte dbt", log_prints=True)
def elt_pipeline(run_extract: bool = True, dbt_select: str | None = None):
    if run_extract:
        if not AIRBYTE_CONNECTION_IDS:
            raise ValueError("Falta AIRBYTE_CONNECTION_IDS en el archivo .env")
        for connection_id in AIRBYTE_CONNECTION_IDS:
            sync_airbyte(connection_id)
    build_dbt(select=dbt_select)
    return {"status": "success"}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        elt_pipeline.serve(
            name="elt-diario",
            cron="0 6 * * *",
            parameters={"run_extract": True, "dbt_select": None},
            tags=["airbyte", "dbt"],
        )
    else:
        elt_pipeline()
