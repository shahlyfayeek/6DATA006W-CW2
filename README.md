# 6DATA006W Coursework 2: Warehouse IoT data pipeline on Azure

- **Student ID:** 20521398 (last digit 8, Track EVEN)
- **Video:** [Phase 2 cloud pipeline (2:30)](https://drive.google.com/file/d/1B27cnJkjqgRRim3wmYiBqTF_fhoWWyVZ/view)

## Dataset

[Warehouse IoT Multi-Source Operations Data](https://www.kaggle.com/datasets/colabsss/warehouse-iot-multi-source-operations-data) by colabsss on Kaggle. Accessed 8 December 2026. Licence: CC0 Public Domain.

`data/raw/warehouse_iot_dataset.csv` is the unmodified original: 2,500 rows and 18 columns, listed in [docs/data_profile.md](docs/data_profile.md).

## Data that is not from Kaggle

- **Derived:** the standard Silver columns, including the `summary_context` sentence, are calculated from the original columns.
- **Synthetic:** 100 stock changes (seed 42) demonstrate SCD Type 2, marked `synthetic` in `value_source`. Seven made-up product IDs test the Silver reject rule and are never saved.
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
