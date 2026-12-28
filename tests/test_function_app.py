"""Checks for the Azure Function. They use made-up window results, so Azure is not needed."""

import json
import logging
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Let Python find function_app.py
FOLDER = Path(__file__).resolve().parent.parent / "phase2_streaming" / "azure_function"
sys.path.append(str(FOLDER))
import function_app


def make_line(risk, warehouse="W1"):
    """Build one made-up result line, like the ones from Stream Analytics."""
    return json.dumps({
        "category": warehouse,
        "WindowEnd": "2027-01-01T00:00:10.0000000Z",
        "EventVolume": 30,
        "AvgMetricValue": risk,
        "MaxLatencyMs": 118000,
    })


def test_alert_only_above_the_limit():
    text = "\n".join(make_line(risk) for risk in (0.5, 0.75, 0.7501, 0.9))
    records, summary = function_app.process_file(text, "test.json")
    types = [record["record_type"] for record in records]
    assert types == ["WINDOW_OK", "WINDOW_OK", "LOW_STOCK_ALERT", "LOW_STOCK_ALERT"]
    assert summary["alerts"] == 2


def test_bad_lines_do_not_stop_the_good_ones():
    lines = [make_line(0.9), '{"category": "W2", "Avg', "[]", '{"category": "W3"}', "", make_line(0.1)]
    records, summary = function_app.process_file("\n".join(lines), "test.json")
    assert len(records) == 2
    assert summary["bad_lines"] == 3


def test_empty_file():
    records, summary = function_app.process_file("", "test.json")
    assert records == []
    assert summary["windows"] == 0


def test_alert_is_logged_as_json_warning(caplog):
    caplog.set_level(logging.INFO)
    function_app.process_file(make_line(0.9), "test.json")
    warnings = [r for r in caplog.records if r.levelname == "WARNING"]
    assert len(warnings) == 1
    assert json.loads(warnings[0].message)["warehouse"] == "W1"


def test_azure_settings_and_function_run(caplog):
    caplog.set_level(logging.INFO)
    function = function_app.app.get_functions()[0]
    trigger = function.get_trigger().get_dict_repr()
    assert trigger["path"] == "streaming-sink/{name}"
    assert trigger["connection"] == "SINK_STORAGE"
    assert str(getattr(trigger["source"], "value", trigger["source"])) == "EventGrid"

    # Run the real function with a pretend file that starts with the invisible marker
    pretend_file = MagicMock()
    pretend_file.name = "streaming-sink/test.json"
    pretend_file.read.return_value = make_line(0.9).encode("utf-8-sig")
    function.get_user_function()(pretend_file)
    assert "LOW_STOCK_ALERT" in caplog.text
