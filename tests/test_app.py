"""Tests for the Streamlit dashboard. They use the saved copy, so nothing contacts Azure."""

from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

FOLDER = Path(__file__).parents[1] / "phase3_serving"


@pytest.fixture
def app(monkeypatch):
    """Open the dashboard with no Cosmos DB settings, as if Azure could not be reached."""
    monkeypatch.setenv("COSMOS_ENDPOINT", "")
    monkeypatch.setenv("COSMOS_KEY", "")
    st.cache_data.clear()
    return AppTest.from_file(str(FOLDER / "app.py"), default_timeout=30).run()


def test_saved_copy_is_used_when_cosmos_fails(app):
    assert not app.exception
    assert "saved copy" in app.warning[0].value
    assert app.metric[0].value == "300"


def test_warehouse_filter_keeps_one_warehouse(app):
    app.selectbox[0].select("W2").run()
    assert app.metric[0].value == "100"
    assert set(app.dataframe[0].value["Warehouse"]) == {"W2"}


def test_table_shows_the_ten_lowest_stock_levels(app):
    records = pd.read_parquet(FOLDER / "dashboard_products.parquet")
    expected = sorted(records["primary_metric"])[:10]
    assert list(app.dataframe[0].value["Stock (units)"]) == expected


def test_choosing_the_saved_copy_shows_no_warning(app):
    app.radio[0].set_value("Saved Parquet copy").run()
    assert len(app.warning) == 0
