"""
Task 2.1: replay warehouse rows as live events and send them to Azure Event Hubs.

These are REPLAYED events, not live sensor readings. Each one is built from a real Kaggle row.
Two things are added by this script and are not Kaggle data:
  - event_type: the file does not say what activity took place, so a fixed rule chooses it
  - event_timestamp: the time of the replay (the original Timestamp is kept in the replay log)

Practice run, no Azure:   python phase2_streaming/producer.py --dry-run --limit 50
Real run:                 python phase2_streaming/producer.py
Stop early:               press Ctrl+C
"""

import argparse
import asyncio
import csv
import json
import os
import signal
from datetime import UTC, datetime
from pathlib import Path

from azure.eventhub import EventData
from azure.eventhub.aio import EventHubProducerClient
from azure.eventhub.exceptions import EventHubError
from dotenv import load_dotenv

# Find the project folder from this file's location, so the script runs from any folder
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_FOLDER / "data" / "raw" / "warehouse_iot_dataset.csv"
EVIDENCE_FOLDER = PROJECT_FOLDER / "docs" / "evidence"

# Coursework limit from the brief: above this stock risk, a shelf counts as low on stock
ALERT_LIMIT = 0.75

# Activities given in turn to the rows that are not alerts
NORMAL_EVENT_TYPES = ["rfid_scan", "pick", "pack"]

# How many times to try sending a batch, and how many failed batches in a row end the run
MAX_ATTEMPTS = 3
MAX_FAILED_BATCHES = 3


# ---------- Step 1: read the warehouse rows ----------

def load_rows(low_stock_only=False):
    """Read the original CSV in timestamp order. The file itself is never changed."""
    with open(RAW_FILE, newline="") as file:
        rows = list(csv.DictReader(file))

    # Remember each row's position, so an event can be traced back to its row
    for position, row in enumerate(rows, start=1):
        row["row_number"] = position

    # The brief asks for timestamp order. This date format sorts correctly as text.
    rows.sort(key=lambda row: (row["Timestamp"], row["row_number"]))

    # Optional: keep only the real rows that are low on stock, to test the alert in task 2.3
    if low_stock_only:
        rows = [row for row in rows if stock_risk(row) > ALERT_LIMIT]
    return rows


# ---------- Step 2: turn one row into one event ----------

def stock_risk(row):
    """Return 1 - stock / capacity, kept between 0 (full shelf) and 1 (empty shelf)."""
    stock = float(row["Current_Stock_Level"])
    capacity = float(row["Stock_Capacity"])

    # A shelf with no capacity cannot hold stock, so treat it as the highest risk.
    # This also avoids dividing by zero.
    if capacity <= 0:
        return 1.0

    # Stock can be above capacity, which would give a negative risk, so clip it to 0..1
    risk = 1 - stock / capacity
    return round(min(max(risk, 0.0), 1.0), 4)


def choose_event_type(row):
    """Low-stock rows become alerts. Other rows take turns: rfid_scan, pick, pack."""
    if stock_risk(row) > ALERT_LIMIT:
        return "alert"
    turn = (row["row_number"] - 1) % len(NORMAL_EVENT_TYPES)
    return NORMAL_EVENT_TYPES[turn]


def make_event(row, replay_time):
    """Build the seven fields that the brief asks for."""
    return {
        # Same row, same ID. The word "replay" labels where the event came from.
        "event_id": f"replay-{row['row_number']:06d}",
        "product_id": row["Product_ID"].strip(),
        "category": row["Warehouse_ID"].strip(),
        "event_type": choose_event_type(row),
        "metric_value": stock_risk(row),
        # The source delay is in seconds and the brief wants milliseconds
        "latency_ms": int(float(row["Transport_Delay_sec"]) * 1000),
        # Replay time in UTC, for example 2026-12-28T16:30:00.123Z
        "event_timestamp": replay_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
    }


# ---------- Step 3: make events at a steady speed ----------

async def make_events(rows, rate, queue, stop):
    """Put `rate` events per second into the queue until the rows end or a stop is requested."""
    clock = asyncio.get_running_loop()
    start = clock.time()

    for number, row in enumerate(rows):
        # Work out when this event is due, and wait until then.
        # Counting from the start stops small delays from adding up.
        wait = start + number / rate - clock.time()
        if wait > 0:
            await asyncio.sleep(wait)
        if stop.is_set():
            break
        event = make_event(row, datetime.now(UTC))
        await queue.put((row, event))

    # None tells the sender that no more events are coming
    await queue.put(None)


# ---------- Step 4: send events in small batches ----------

async def send_with_retry(client, events):
    """Send one batch. Try up to three times, and return True if it was sent."""
    # In a practice run there is no client, so nothing is sent
    if client is None:
        return True

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            batch = await client.create_batch()
            for event in events:
                message = EventData(json.dumps(event))
                message.content_type = "application/json"
                # Label the origin on the message too, outside the seven fields
                message.properties = {"origin": "replayed from Kaggle rows"}
                batch.add(message)
            await client.send_batch(batch)
            return True
        except EventHubError as error:
            # Show only the type of error, because the full text could include private details
            print(f"  Send failed (attempt {attempt} of {MAX_ATTEMPTS}): {type(error).__name__}")
            if attempt < MAX_ATTEMPTS:
                # Wait longer each time (1 s, then 2 s) to give the service time to recover
                await asyncio.sleep(2 ** (attempt - 1))
    return False


async def send_events(client, queue, batch_size, stop, log_writer):
    """Take events from the queue, send them in batches, and return the totals."""
    totals = {"sent": 0, "failed": 0}
    failed_in_a_row = 0
    finished = False

    while not finished:
        # Collect one batch. The last batch can be smaller.
        group = []
        while len(group) < batch_size:
            item = await queue.get()
            if item is None:
                finished = True
                break
            group.append(item)
        if not group:
            break

        # Send the batch and count the result
        was_sent = await send_with_retry(client, [event for _, event in group])
        status = "sent" if was_sent else "failed"
        totals[status] += len(group)
        # A practice run sends nothing, so never label its events as sent
        label = "practice" if client is None else status

        # Record the original time next to the replay time for every event
        for row, event in group:
            log_writer.writerow(
                [event["event_id"], row["Timestamp"], event["event_timestamp"], label]
            )

        last = group[-1][1]
        print(
            f"{datetime.now():%H:%M:%S}  {label} {len(group):>2}  "
            f"total {totals['sent']:>5}  failed {totals['failed']:>3}  "
            f"last: {last['product_id']} {last['category']} {last['event_type']:<9} "
            f"risk {last['metric_value']:.2f}"
        )

        # If several batches fail in a row, something is wrong, so stop instead of carrying on
        failed_in_a_row = 0 if was_sent else failed_in_a_row + 1
        if failed_in_a_row >= MAX_FAILED_BATCHES and not stop.is_set():
            print("Too many failed batches in a row. Stopping.")
            stop.set()

    return totals


# ---------- Step 5: connect, run and shut down cleanly ----------

def create_client():
    """Connect to Event Hubs using the settings in .env. Nothing secret is printed."""
    load_dotenv(PROJECT_FOLDER / ".env")
    connection = os.getenv("EVENT_HUB_CONNECTION_STRING")
    name = os.getenv("EVENT_HUB_NAME")
    if not connection or not name:
        raise SystemExit("Add EVENT_HUB_CONNECTION_STRING and EVENT_HUB_NAME to .env first.")

    # The library can retry by itself. Turn that off so that our own retries are the only ones.
    return EventHubProducerClient.from_connection_string(
        connection, eventhub_name=name, retry_total=0
    )


async def run(options):
    """Run the event maker and the sender together, then print a summary."""
    rows = load_rows(options.low_stock_only)[: options.limit]
    client = None if options.dry_run else create_client()

    # Ctrl+C (SIGINT) or a stop request from the system (SIGTERM) sets this flag,
    # so events already made are still sent before the script ends
    stop = asyncio.Event()
    for stop_signal in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(stop_signal, stop.set)

    print("=" * 78)
    print("EVENT PRODUCER: " + ("PRACTICE RUN, nothing is sent" if options.dry_run else "LIVE"))
    print("=" * 78)
    print("Origin      replayed Kaggle rows" + (", low stock only" if options.low_stock_only else ""))
    print(f"Events      {len(rows):,} at {options.rate} per second\n")

    # Practice runs, low-stock runs and full runs each keep their own log
    log_name = "2.1_replay_log"
    if options.low_stock_only:
        log_name += "_low_stock"
    if options.dry_run:
        log_name += "_practice"
    log_path = EVIDENCE_FOLDER / f"{log_name}.csv"

    start = asyncio.get_running_loop().time()
    queue = asyncio.Queue()
    try:
        # The log is opened once, before the stream starts, so it cannot slow the events down
        with open(log_path, "w", newline="") as log_file:  # noqa: ASYNC230
            log_writer = csv.writer(log_file)
            log_writer.writerow(["event_id", "original_timestamp", "replay_timestamp", "status"])
            # gather runs both tasks at once: one makes events while the other sends them
            _, totals = await asyncio.gather(
                make_events(rows, options.rate, queue, stop),
                send_events(client, queue, options.rate, stop, log_writer),
            )
    finally:
        # Always close the connection, even after an error
        if client is not None:
            await client.close()
    seconds = asyncio.get_running_loop().time() - start

    print("\n" + "=" * 78)
    print("STOPPED EARLY" if stop.is_set() else "FINISHED")
    print(f"{'Practised' if options.dry_run else 'Sent':<12}{totals['sent']:,}")
    print(f"Failed      {totals['failed']:,}")
    print(f"Time        {seconds:.1f} s")
    print(f"Replay log  docs/evidence/{log_path.name}")
    print("=" * 78)


def read_options():
    """Read the settings typed after the file name in the terminal."""
    parser = argparse.ArgumentParser(description="Replay warehouse rows to Azure Event Hubs")
    parser.add_argument("--rate", type=int, default=10, choices=range(5, 21), metavar="5-20",
                        help="events per second (default 10)")
    parser.add_argument("--limit", type=int, help="stop after this many events")
    parser.add_argument("--dry-run", action="store_true", help="practice without Azure")
    parser.add_argument("--low-stock-only", action="store_true",
                        help="replay only the real low-stock rows, to test the alert")
    return parser.parse_args()


if __name__ == "__main__":
    asyncio.run(run(read_options()))
