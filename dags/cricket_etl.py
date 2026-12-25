from datetime import datetime, timedelta

from airflow.sdk import dag, task


@dag(
    schedule="@hourly",  # 24 calls a day
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
)
def cricket_etl():
    @task
    def extract_task() -> str:
        from etl.extract import extract
        return extract()

    @task
    def transform_load_task(path: str) -> None:
        from etl.load import load
        from etl.transform import transform_file
        load(*transform_file(path))

    transform_load_task(extract_task())


cricket_etl()
