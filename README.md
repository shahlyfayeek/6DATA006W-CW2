# 6DATA006W Big Data Analytics: Coursework 2

**Azure data pipeline portfolio: GlobalMart warehouse operations**

| Item | Value |
|---|---|
| Student ID | _to be added by student_ |
| Terminal digit (D0) | 8 |
| Track | EVEN: Warehouse IoT & Multi-Source Operations |
| Video link | _to be added_ |

## Overview

This project builds a four-phase data platform on Microsoft Azure using a public warehouse IoT dataset. Phase 1 stores and cleans the data in Bronze, Silver and Gold Delta Lake tables with PySpark. Phase 2 replays warehouse rows as live events through Event Hubs, Stream Analytics and an Azure Function. Phase 3 serves the results through Cosmos DB, Azure Data Explorer and a Streamlit dashboard. Phase 4 adds a machine learning classifier, an LLM summary script and content safety checks.

## Progress

| Phase | Status |
|---|---|
| Setup | Done |
| 1. Lakehouse | In progress |
| 2. Streaming | Not started |
| 3. Serving | Not started |
| 4. MLOps and AI | Not started |

## Dataset

| Item | Value |
|---|---|
| Name | Warehouse IoT Multi-Source Operations Data |
| Publisher | colabsss (Kaggle) |
| Link | https://www.kaggle.com/datasets/colabsss/warehouse-iot-multi-source-operations-data |
| File | `warehouse_iot_dataset.csv` |
| Row count and columns | 2,500 rows, 18 columns |
| Licence | CC0: Public Domain (as stated on Kaggle, version 1) |
| Date accessed | _to be added by student_ |

To download it again with the Kaggle CLI (after logging in), run this from the project root:

```bash
kaggle datasets download -d colabsss/warehouse-iot-multi-source-operations-data --unzip -p data/raw
```

The files in `data/raw/` are the unmodified originals.

## Folder structure

```
phase1_lakehouse/    Bronze, Silver, Gold, SCD Type 2 and Spark plan comparison
phase2_streaming/    Event producer, Stream Analytics query and Azure Function
phase3_serving/      Cosmos DB, KQL queries and Streamlit dashboard
phase4_mlops/        Machine learning, LLM script and content safety
data/raw/            Original Kaggle file (never modified)
docs/                Data profile
docs/evidence/       Saved outputs, screenshots and the evidence log
.github/workflows/   Automatic code checks
```

## Setup

You need Python 3.11, Java 17 and git. These commands are for a Mac with Homebrew.

```bash
brew install openjdk@17
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and fill in the storage key. Never commit `.env`.

## How to run each phase

The code is mainly in Jupyter notebooks. Open one in VS Code, choose the `.venv` Python as the kernel, then click **Run All**.

To check the setup, run `phase1_lakehouse/environment_test.ipynb`. It should end with `RESULT: PASSED`.

To check the Azure connection, run `phase1_lakehouse/azure_connection_test.ipynb`. It needs the storage key in `.env`.

The checks on the original data are in `phase1_lakehouse/data_profile.ipynb`, and the results are in `docs/data_profile.md`.

Notebooks and commands are added here as each phase is finished.

- **Phase 1:** run these notebooks in `phase1_lakehouse/` in order:
  1. `bronze_layer.ipynb`: copies the original CSV to Azure and saves it as a Bronze Delta table with audit columns
- **Phase 2:** _to be added_
- **Phase 3:** _to be added_
- **Phase 4:** _to be added_

## Azure resources

| Resource | Name | Settings |
|---|---|---|
| Resource group | `rg-bda-cw2` | Korea Central |
| Storage account (ADLS Gen2) | `stbdacw1398` | Hierarchical namespace on; containers `bronze`, `silver`, `gold` |

Other resources and the teardown evidence are added as each phase is finished. No keys or subscription IDs are recorded here.

## Simulated and derived data

Any simulated data in this project is synthetic and does **not** come from Kaggle. It is generated with a fixed random seed, so every run gives the same result, and it is labelled as synthetic in the code. The original Kaggle file is never changed.

Planned items, updated as each one is built:

- **Synthetic:** the stock changes used to demonstrate SCD Type 2 history (Phase 1.2).
- **Replayed:** warehouse rows re-sent as live events, with any new replay time kept separate from the original `Timestamp` (Phase 2).
- **Derived:** extra columns calculated from the original fields, such as `summary_context`.
