from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# 1. Default settings for all tasks in this DAG
default_args = {
    'owner': 'vanris',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# 2. Define the DAG
with DAG(
    'stock_data_ingestion_v1',
    default_args=default_args,
    description='My first stock data pipeline',
    schedule_interval=timedelta(days=1), # Run every day
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['finance'],
) as dag:

    # 3. Define the Task
    # This task runs your script inside the Docker container
    fetch_stocks = BashOperator(
        task_id='fetch_apple_and_tesla',
        bash_command='python /opt/airflow/scripts/extract_data.py docker'
    )

    # 2. Transform data using dbt
    # We tell Airflow to go into the transform folder and run dbt
    run_transformations = BashOperator(
        task_id='run_dbt_transformations',
        bash_command='cd /opt/airflow/transform && /home/airflow/.local/bin/dbt run --profiles-dir /opt/airflow/dbt_profiles '
    )

    run_tests = BashOperator(
        task_id='run_dbt_tests',
        bash_command='cd /opt/airflow/transform && /home/airflow/.local/bin/dbt test --profiles-dir /opt/airflow/dbt_profiles '
    )

    # 3. Define task dependencies
    fetch_stocks >> run_transformations >> run_tests