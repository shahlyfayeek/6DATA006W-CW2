# Data profile

Created by `phase1_lakehouse/data_profile.ipynb` from the original Kaggle file.

- **Source:** https://www.kaggle.com/datasets/colabsss/warehouse-iot-multi-source-operations-data
- **Publisher:** colabsss
- **Licence:** CC0: Public Domain (as stated on Kaggle)
- **Date accessed:** _to be added by student_

## Summary

```
==============================================================
DATA PROFILE: original Kaggle file
==============================================================
File                      warehouse_iot_dataset.csv
Size                      240,751 bytes
Rows and columns          2,500 rows, 18 columns
Columns matching brief    18 of 18
Extra columns             0

Empty values              0
Duplicate rows            0
Bad or empty Product_ID   0
Capacity of 0 or less     0
Stock above capacity      91
Low stock (below 25%)     688
Repeated Order_ID values  301

Timestamps                2024-01-01 00:00:00 to 2024-01-18 08:30:00
Target 0 / 1              1,702 / 798 (31.9% at risk)
Target = stock < demand   2,500 of 2,500 rows
Products / warehouses     100 / 3
Warehouse-product pairs   300
==============================================================
```

## Columns

| Column | Type | Empty | Distinct |
|---|---|---|---|
| `Timestamp` | object | 0 | 2,500 |
| `Warehouse_ID` | object | 0 | 3 |
| `Section_ID` | object | 0 | 20 |
| `Shelf_ID` | object | 0 | 30 |
| `Product_ID` | object | 0 | 100 |
| `RFID_Tag_ID` | object | 0 | 2,466 |
| `Current_Stock_Level` | int64 | 0 | 195 |
| `Stock_Capacity` | int64 | 0 | 150 |
| `Temperature_C` | float64 | 0 | 910 |
| `Humidity_%` | float64 | 0 | 1,807 |
| `Order_ID` | object | 0 | 2,199 |
| `Order_Quantity` | int64 | 0 | 49 |
| `Order_Fulfillment_Time_sec` | int64 | 0 | 477 |
| `Picking_Route_ID` | object | 0 | 49 |
| `Agent_ID` | object | 0 | 99 |
| `Transport_Delay_sec` | int64 | 0 | 120 |
| `Actual_Demand` | int64 | 0 | 110 |
| `Target` | int64 | 0 | 2 |

## Number columns

| Column | Min | Mean | Max |
|---|---|---|---|
| `Current_Stock_Level` | 5 | 100.99 | 199 |
| `Stock_Capacity` | 150 | 225.54 | 299 |
| `Temperature_C` | 18.01 | 22.99 | 28 |
| `Humidity_%` | 35 | 52.54 | 70 |
| `Order_Quantity` | 1 | 24.43 | 49 |
| `Order_Fulfillment_Time_sec` | 20 | 258.83 | 499 |
| `Transport_Delay_sec` | 0 | 60.65 | 119 |
| `Actual_Demand` | 10 | 65.09 | 119 |
| `Target` | 0 | 0.32 | 1 |

## Notes for later phases

- There is one file, so nothing needs joining.
- `Order_ID` repeats, so `record_id` is built from the file name and row position.
- Stock is above capacity in 91 rows, so the stock-risk ratio is clipped to 0..1.
- There are 100 products, so the SCD Type 2 batch can change at most 100.
- `Target` equals `Current_Stock_Level < Actual_Demand` in 2,500 of 2,500 rows,
  so using both columns as model inputs in Phase 4 leaks the answer.
