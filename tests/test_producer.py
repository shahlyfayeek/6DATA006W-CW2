"""Checks for producer.py. They use made-up rows and a pretend client, so Azure is not needed."""

import asyncio
import sys
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from azure.eventhub.exceptions import ConnectError

# Let Python find producer.py
sys.path.append(str(Path(__file__).resolve().parent.parent / "phase2_streaming"))
import producer


def make_row(stock=50, capacity=100, row_number=1):
    """Build one made-up row (not Kaggle data)."""
    return {
        "Timestamp": "2024-01-01 00:00:00",
        "Product_ID": "P100",
        "Warehouse_ID": "W1",
        "Current_Stock_Level": str(stock),
        "Stock_Capacity": str(capacity),
        "Transport_Delay_sec": "80",
        "row_number": row_number,
    }


def make_client(results):
    """Build a pretend Event Hubs client. `results` says what each send does."""
    client = MagicMock()
    client.create_batch = AsyncMock(return_value=MagicMock())
    client.send_batch = AsyncMock(side_effect=results)
    return client


def skip_waiting(monkeypatch):
    """Replace the retry wait with no wait, so the tests run fast."""
    monkeypatch.setattr(producer.asyncio, "sleep", AsyncMock())


def test_stock_risk_normal_clipped_and_zero_capacity():
    assert producer.stock_risk(make_row(25, 100)) == 0.75
    assert producer.stock_risk(make_row(120, 100)) == 0.0
    assert producer.stock_risk(make_row(0, 0)) == 1.0


def test_event_types_follow_the_rule():
    types = [producer.choose_event_type(make_row(row_number=n)) for n in (1, 2, 3, 4)]
    assert types == ["rfid_scan", "pick", "pack", "rfid_scan"]
    assert producer.choose_event_type(make_row(stock=10)) == "alert"
    # Exactly 0.75 is not above the limit
    assert producer.choose_event_type(make_row(stock=25)) != "alert"


def test_event_has_exactly_the_seven_fields():
    event = producer.make_event(make_row(), datetime(2027, 1, 1, tzinfo=UTC))
    assert event == {
        "event_id": "replay-000001",
        "product_id": "P100",
        "category": "W1",
        "event_type": "rfid_scan",
        "metric_value": 0.5,
        "latency_ms": 80000,
        "event_timestamp": "2027-01-01T00:00:00.000Z",
    }


def test_real_rows_are_in_time_order():
    rows = producer.load_rows()
    times = [row["Timestamp"] for row in rows]
    assert len(rows) == 2500
    assert times == sorted(times)
    assert len(producer.load_rows(low_stock_only=True)) == 688


def test_failed_send_is_tried_again(monkeypatch):
    skip_waiting(monkeypatch)
    client = make_client([ConnectError("test"), None])
    assert asyncio.run(producer.send_with_retry(client, [{"a": 1}])) is True
    assert client.send_batch.await_count == 2


def test_gives_up_after_three_attempts(monkeypatch):
    skip_waiting(monkeypatch)
    client = make_client([ConnectError("test")] * 3)
    assert asyncio.run(producer.send_with_retry(client, [{"a": 1}])) is False
    assert client.send_batch.await_count == 3


def test_stream_stops_after_three_failed_batches(monkeypatch):
    monkeypatch.setattr(producer, "send_with_retry", AsyncMock(return_value=False))

    async def scenario():
        queue, stop = asyncio.Queue(), asyncio.Event()
        for number in range(1, 16):
            row = make_row(row_number=number)
            queue.put_nowait((row, producer.make_event(row, datetime.now(UTC))))
        queue.put_nowait(None)
        totals = await producer.send_events(None, queue, 5, stop, MagicMock())
        return totals, stop.is_set()

    assert asyncio.run(scenario()) == ({"sent": 0, "failed": 15}, True)
