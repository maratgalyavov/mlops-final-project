import pendulum
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook


DAG_ID = "daily_metrics"
CONN_ID = "ads_postgres"


def aggregate_metrics(**_kwargs):
    hook = PostgresHook(postgres_conn_id=CONN_ID)
    with hook.get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*), AVG(price) FROM ads")
        ads_total, avg_price = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM search_logs")
        searches, = cur.fetchone()
        cur.execute(
            """
            INSERT INTO daily_metrics (date, ads_total, searches, avg_price, calculated_at)
            VALUES (CURRENT_DATE, %s, %s, %s, NOW())
            ON CONFLICT (date) DO UPDATE
              SET ads_total = EXCLUDED.ads_total,
                  searches = EXCLUDED.searches,
                  avg_price = EXCLUDED.avg_price,
                  calculated_at = NOW();
            """,
            (ads_total or 0, searches or 0, avg_price),
        )
        conn.commit()


with DAG(
    dag_id=DAG_ID,
    schedule_interval="@hourly",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"owner": "airflow"},
    tags=["semantic-search", "etl"],
) as dag:
    aggregate = PythonOperator(
        task_id="aggregate_daily_metrics",
        python_callable=aggregate_metrics,
        provide_context=True,
    )

    aggregate

