"""
Task 2.3: check every window result and raise an alert when stock is low.

Stream Analytics saves one line of JSON per warehouse for every 10 seconds.
Azure runs this function each time one of those files is created or added to.

The 0.75 limit is a coursework threshold from the brief. It is not a real warehouse policy.
"""

import json
import logging

import azure.functions as func

# Average stock risk above this limit raises an alert (coursework threshold)
ALERT_LIMIT = 0.75

app = func.FunctionApp()


# ---------- Step 1: read the lines in the file ----------

def read_windows(text):
    """Turn line-separated JSON into a list of windows. Also count lines that cannot be read."""
    windows = []
    bad_lines = 0
    for line in text.splitlines():
        # Skip empty lines
        if not line.strip():
            continue
        try:
            window = json.loads(line)
            # Check now that the values we need exist and that the average is a number
            window["AvgMetricValue"] = float(window["AvgMetricValue"])
            window["category"], window["WindowEnd"]
            windows.append(window)
        except (ValueError, KeyError, TypeError):
            # One damaged line should not stop the others from being checked
            bad_lines += 1
    return windows, bad_lines


# ---------- Step 2: decide and write a log record ----------

def make_record(window, file_name):
    """Build the log record for one window. It is an alert if the average risk is above the limit."""
    is_alert = window["AvgMetricValue"] > ALERT_LIMIT
    return {
        "record_type": "LOW_STOCK_ALERT" if is_alert else "WINDOW_OK",
        # The file is read again each time it grows, so the same window can be logged twice.
        # The same window always gets the same ID, so repeats are easy to remove.
        "window_id": f"{window['category']}_{window['WindowEnd']}",
        "warehouse": window["category"],
        "window_end": window["WindowEnd"],
        "avg_stock_risk": round(window["AvgMetricValue"], 4),
        "limit": ALERT_LIMIT,
        "event_volume": window.get("EventVolume"),
        "max_latency_ms": window.get("MaxLatencyMs"),
        "source_file": file_name,
    }


def process_file(text, file_name):
    """Check every window in one file, log the results and return the records."""
    windows, bad_lines = read_windows(text)
    records = [make_record(window, file_name) for window in windows]

    # Each message is JSON, so Application Insights can search by warehouse, risk and so on
    for record in records:
        if record["record_type"] == "LOW_STOCK_ALERT":
            logging.warning(json.dumps(record))
        else:
            logging.info(json.dumps(record))

    # One summary line for the whole file
    summary = {
        "record_type": "FILE_SUMMARY",
        "source_file": file_name,
        "windows": len(records),
        "alerts": sum(record["record_type"] == "LOW_STOCK_ALERT" for record in records),
        "bad_lines": bad_lines,
    }
    logging.info(json.dumps(summary))
    return records, summary


# ---------- Step 3: the part that Azure runs ----------

# path: watch every file in the streaming-sink container
# connection: the name of the app setting that holds the storage connection string (not the value)
# source: Event Grid tells the function about new files. Microsoft requires this for ADLS Gen2.
@app.function_name("check_stock_windows")
@app.blob_trigger(
    arg_name="result_file",
    path="streaming-sink/{name}",
    connection="SINK_STORAGE",
    source="EventGrid",
)
def check_stock_windows(result_file: func.InputStream):
    """Read the file that changed and check its windows."""
    # utf-8-sig also copes with an invisible marker that some tools add to the start of a file
    text = result_file.read().decode("utf-8-sig")
    process_file(text, result_file.name)
