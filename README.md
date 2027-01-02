# 6DATA006W Coursework 2: Warehouse IoT data pipeline on Azure

- **Student ID:** 20521398 (last digit 8, Track EVEN)
- **Video (2:30):** [OneDrive](https://universityofwestminster-my.sharepoint.com/:v:/r/personal/w2052139_westminster_ac_uk/_layouts/15/stream.aspx?id=%2Fpersonal%2Fw2052139_westminster_ac_uk%2FDocuments%2Fphase2_cloud_pipeline.mp4&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJTdHJlYW1XZWJBcHAiLCJyZWZlcnJhbFZpZXciOiJTaGFyZURpYWxvZy1MaW5rIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXcifX0%3D&share=cQri6rMrKZPoTaJKKfBK7befEgUDhzsFiH33sroGni3aaiGn_A) (needs a University of Westminster sign-in). Backup: [Google Drive](https://drive.google.com/file/d/1B27cnJkjqgRRim3wmYiBqTF_fhoWWyVZ/view)

## Dataset

[Warehouse IoT Multi-Source Operations Data](https://www.kaggle.com/datasets/colabsss/warehouse-iot-multi-source-operations-data) by colabsss on Kaggle. Accessed 8 December 2026. Licence: CC0 Public Domain.

`data/raw/warehouse_iot_dataset.csv` is the unmodified original: 2,500 rows and 18 columns, listed in [docs/data_profile.md](docs/data_profile.md).

## Data that is not from Kaggle

- **Derived:** the standard Silver columns, including the `summary_context` sentence, are calculated from the original columns.
- **Synthetic:** 100 stock changes (seed 42) demonstrate SCD Type 2, marked `synthetic` in `value_source`. Seven made-up product IDs test the Silver reject rule and are never saved.
- **Written for testing:** the 14 prompts in `phase4_mlops/safety_prompts.json`. Some are harmful on purpose, to show that the safety filter blocks them.
- **Replayed:** the live events are real rows sent again. `event_type` and `event_timestamp` are added by `producer.py`.

## Setup

Needs Python 3.11 and Java 17.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your storage key to `.env`, then run the `phase1_lakehouse/` notebooks in this order: `bronze_layer`, `silver_layer`, `gold_layer`, `scd2_product_state`, `rdd_dataframe_comparison`.

For Phase 2, add the Event Hubs settings to `.env` and run `python phase2_streaming/producer.py`. Add `--dry-run` to practise without Azure.

For Phase 3, add the Cosmos DB settings to `.env` and run `phase3_serving/cosmos_db.ipynb`. Then run `phase3_serving/adx_export.ipynb`, upload `adx_records.csv` to a [free Azure Data Explorer cluster](https://aka.ms/kustofree) as the table `warehouse_records`, and run the queries in `phase3_serving/adx_queries/`.

To open the dashboard, run `streamlit run phase3_serving/app.py`. It uses the saved copy in `dashboard_products.parquet` (made by `export_dashboard_data.ipynb`) if Cosmos DB cannot be reached.

For Phase 4, run `phase4_mlops/automl_data.ipynb` to make the training files for Azure AutoML. For the AI summary, add the Microsoft Foundry settings to `.env` and run `python phase4_mlops/llm_inference.py --warehouse W2`. The safety tests are in `phase4_mlops/safety_tests.ipynb`.

Run `ruff check .` and `pytest` to check the code. GitHub Actions does the same after every push.
