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
| `1.1-f_gold_delta_history.png` | Delta history of the Gold table: two versions of 300 rows, one from each run | 1.1 Gold | Phase 1 (Gold layer) |
| `1.2-a_scd2_before_merge.png` | Three example products before the MERGE, each with one current row | 1.2 SCD Type 2 | Phase 1 (SCD Type 2) |
| `1.2-b_scd2_merge_metrics.png` | MERGE metrics: 90 rows closed, 90 inserted, 0 deleted | 1.2 SCD Type 2 | Phase 1 (SCD Type 2) |
| `1.2-c_scd2_delta_history.png` | Delta history of the stock table: the first write, the MERGE, and the repeated MERGE that changed nothing | 1.2 SCD Type 2 | Phase 1 (SCD Type 2) |
| `1.2-d_scd2_summary.png` | Summary of the synthetic batch, both MERGE runs and the final checks | 1.2 SCD Type 2 | Phase 1 (SCD Type 2) |
| `1.2-e_scd2_after_merge.png` | The same three products after the MERGE: two have a closed row and a new row, one is unchanged | 1.2 SCD Type 2 | Phase 1 (SCD Type 2) |
| `1.3-a_spark_ui_stages.png` | Spark UI stages for both ways of counting: tasks, input and shuffle sizes | 1.3 RDD and DataFrame | Phase 1 (RDD and DataFrame comparison) |
| `1.3-b_rdd_lineage.png` | RDD lineage from `toDebugString()`, with the shuffle made by `reduceByKey` | 1.3 RDD and DataFrame | Phase 1 (RDD and DataFrame comparison) |
| `1.3-c_dataframe_physical_plan.png` | Final DataFrame plan, with the shuffle, the generated-code steps and the filters used while reading | 1.3 RDD and DataFrame | Phase 1 (RDD and DataFrame comparison) |
| `1.3-d_comparison_summary.png` | Matching counts, median times, and tasks and shuffle bytes per stage | 1.3 RDD and DataFrame | Phase 1 (RDD and DataFrame comparison) |
| `2.2-a_query_test_results.png` | Stream Analytics query test in the portal with 300 sample events: 8 of the 9 result rows are visible, and all 9 are in `2.2_query_test.txt` | 2.2 Stream Analytics | Phase 2 (Stream Analytics) |
| `2.1-a_event_hub_partitions.png` | The `warehouse-events` hub with 2 partitions and 24-hour retention (still from the screen recording) | 2.1 Event producer | Phase 2 (Event Hubs) |
| `2.1-b_event_hubs_throughput_unit.png` | Event Hubs scale page set to 1 throughput unit (still from the screen recording) | 2.1 Event producer | Phase 2 (Event Hubs) |
| `2.1-c_producer_log_full_replay.png` | End of the full replay: 2,500 sent, 0 failed, 250.0 seconds (still from the screen recording) | 2.1 Event producer | Phase 2 (Event producer) |
| `2.1-d_producer_log_low_stock.png` | End of the low-stock replay: 688 sent, 0 failed, 68.8 seconds (still from the screen recording) | 2.1 Event producer | Phase 2 (Event producer) |
| `2.2-c_json_output.png` | Stream Analytics results in the `streaming-sink` container, one JSON line per warehouse and window (still from the screen recording) | 2.2 Stream Analytics | Phase 2 (Stream Analytics) |
| `2.3-a_low_stock_alerts.png` | First 10 of the 24 low-stock alerts in Application Insights; all 24 are in `2.3_low_stock_alerts.csv` (still from the screen recording) | 2.3 Azure Function | Phase 2 (Azure Function) |
| `2.2-b_stream_analytics_streaming_unit.png` | Stream Analytics scale page set to 1 streaming unit (taken after the job was stopped) | 2.2 Stream Analytics | Phase 2 (Stream Analytics) |
| `2.4-a_resources_after_teardown.png` | The resource group after the Event Hubs namespace and Stream Analytics job were deleted: 7 resources left | Phase 2 teardown | Phase 2 (cost control) |
| `3.1-a_cosmos_bulk_load.png` | Batched upsert of 300 product documents: counts, cost in RU, and the two partition keys compared. This is the second run, so it replaced the same 300 documents | 3.1 Cosmos DB | Phase 3 (Cosmos DB) |
| `3.1-b_request_units.png` | Request Units for a point read, a single-partition query and a cross-partition query | 3.1 Cosmos DB | Phase 3 (Cosmos DB) |
| `3.1-c_cosmos_documents.png` | Product documents in the Azure portal, with `/product_id` as the partition key | 3.1 Cosmos DB | Phase 3 (Cosmos DB) |
| `3.2-a_adx_record_count.png` | 2,500 records imported into the free ADX cluster | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.2-b_adx_query1_aggregation.png` | Query 1: record count, 95th percentile of stock and mean order time for each warehouse | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.2-c_adx_query2_search.png` | Query 2, part A: the 10 lowest-stock records that mention section A07 or A16 in the derived text | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.2-d_adx_query2_word_matching.png` | Query 2, part B: how whole-word and part-word searches change the number of matches | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.2-e_adx_query3_time_chart.png` | Query 3: records per day for each warehouse, using the original timestamps | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.2-f_adx_query2_error.png` | Error in the first version of query 2, part A: `top` can only sort by one column. Fixed by using `order by` and `take` | 3.2 Azure Data Explorer | Phase 3 (Azure Data Explorer) |
| `3.3-a_dashboard_all_warehouses.png` | Streamlit dashboard for all warehouses, reading live from Cosmos DB | 3.3 Streamlit | Phase 3 (Streamlit dashboard) |
| `3.3-b_dashboard_w2_table.png` | Streamlit dashboard filtered to warehouse W2, with the table of the 10 lowest-stock products | 3.3 Streamlit | Phase 3 (Streamlit dashboard) |
| `4.1-a_automl_settings.png` | AutoML job before submitting: classification, target column, 15-minute limit, 20 trials, time-based validation and test data, and the compute cluster | 4.1 AutoML | Phase 4 (AutoML) |
| `4.1-b_automl_timeout_error.png` | Error while setting the limits: the iteration timeout cannot be below 15 minutes. Fixed by changing 5 to 15 | 4.1 AutoML | Phase 4 (AutoML) |
| `4.1-c_automl_model_list.png` | The best AutoML models in order of ROC-AUC, with the champion VotingEnsemble at the top (0.9999 on validation data) | 4.1 AutoML | Phase 4 (AutoML) |
| `4.1-d_automl_feature_importance.png` | Top 4 features of the champion model. Stock and demand are far above the rest, which shows the data leakage | 4.1 AutoML | Phase 4 (AutoML) |
| `4.1-e_automl_confusion_matrix.png` | Champion model on the 375 unseen test rows: 248 and 124 correct, 3 false alarms, 0 missed shortages | 4.1 AutoML | Phase 4 (AutoML) |
| `4.1-f_automl_roc_curve.png` | ROC curve of the champion model on the 375 unseen test rows (area under the curve 0.9999) | 4.1 AutoML | Phase 4 (AutoML) |
| `4.2-a_model_deployment_settings.png` | Settings for the gpt-4.1-mini model in Microsoft Foundry: pay per use, 30,000 tokens per minute, default safety filter | 4.2 LLM summary | Phase 4 (LLM summarisation) |
| `4.2-b_llm_summary.png` | AI summary of 10 real W2 records as checked JSON. The first attempt was rejected for writing numbers as words, and the second passed | 4.2 LLM summary | Phase 4 (LLM summarisation) |
| `4.3-a_content_safety_results.png` | Content Safety scores for 14 test prompts: 8 of 9 harmful blocked, 4 of 5 benign allowed, with both mistakes shown | 4.3 Safety and CI/CD | Phase 4 (Content Safety) |
| `4.3-b_github_actions_green_run.png` | Green GitHub Actions run: linting, the AI script tests and the other project tests all passed | 4.3 Safety and CI/CD | Phase 4 (CI/CD) |
