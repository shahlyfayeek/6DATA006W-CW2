# Evidence log

| File name | What it shows | Task | Report section |
|---|---|---|---|
| `0.3-a_environment_test.png` | PySpark and Delta Lake test passed: 3 rows written and read back, with tool versions | 0.3 Environment | Phase 1 (setup) |
| `0.5-a_github_repo.png` | GitHub repo page: public repo, folder structure and 3 commits | 0.5 Git and GitHub | Phase 1 (setup) |
| `0.5-b_git_log.png` | Git log: the first 3 commits and the files each one changed | 0.5 Git and GitHub | Phase 1 (setup) |
| `0.4-a_data_profile_summary.png` | Data profile summary: row and column counts, quality checks, Target split and leakage check | 0.4 Data profile | Phase 1 (dataset) |
| `1.0-e_azure_connection_test.png` | Spark reached the bronze, silver and gold containers, then wrote and read back 3 test rows | 1.0 Azure connection | Phase 1 (ADLS Gen2) |
| `1.0-f_azure_test_table.png` | The test Delta table in the Azure portal, with its `_delta_log` folder and Parquet files | 1.0 Azure connection | Phase 1 (ADLS Gen2) |
| `1.1-a_bronze_rowcount.png` | Bronze row count, schema and check that every value matches the original CSV | 1.1 Bronze | Phase 1 (Bronze layer) |
| `1.1-b_bronze_azure_table.png` | The Bronze Delta table in the Azure portal, with its `_delta_log` folder and Parquet file | 1.1 Bronze | Phase 1 (Bronze layer) |
| `1.1-c_silver_rowcount.png` | Silver row counts, rejected rows, unique IDs, checks and the nine standard columns | 1.1 Silver | Phase 1 (Silver layer) |
| `1.1-d_silver_azure_partitions.png` | The Silver Delta table in the Azure portal, with one `category=` folder per warehouse | 1.1 Silver | Phase 1 (Silver layer) |
| `1.1-e_gold_rowcount.png` | Gold row count, schema with units, checks and the comparison of the three warehouses | 1.1 Gold | Phase 1 (Gold layer) |
| `1.1-g_gold_azure_table.png` | The Gold Delta table in the Azure portal, with `_delta_log` and one Parquet file from each of the two runs | 1.1 Gold | Phase 1 (Gold layer) |
