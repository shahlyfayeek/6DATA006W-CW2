"""Task 3.3: warehouse stock dashboard.

Run it with:  streamlit run phase3_serving/app.py

It shows 300 records: the latest one for each product in each warehouse.
The values are original Kaggle values from January 2024.
"""

import os
from datetime import datetime
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from azure.core.exceptions import AzureError
from azure.cosmos import CosmosClient
from dotenv import load_dotenv

FOLDER = Path(__file__).parent
SAVED_COPY = FOLDER / "dashboard_products.parquet"
COSMOS = "Cosmos DB"
PARQUET = "Saved Parquet copy"

# One colour for all bars, because each chart shows only one measure
BAR_COLOUR = "#2a78d6"


# ---------- Step 1: load the data ----------

# @st.cache_data keeps the result in memory. Streamlit runs this whole file again every
# time a filter changes, so without the cache each click would query Cosmos DB again.
# ttl=600 means the saved result is thrown away after 600 seconds (10 minutes).
@st.cache_data(ttl=600, show_spinner="Reading from Cosmos DB...")
def load_from_cosmos():
    """Return all product records from Cosmos DB, and the time they were read."""
    load_dotenv(FOLDER.parent / ".env")
    address = os.getenv("COSMOS_ENDPOINT")
    key = os.getenv("COSMOS_KEY")
    if not address or not key:
        raise ValueError("COSMOS_ENDPOINT or COSMOS_KEY is missing from .env")

    # The short time limits stop the dashboard from hanging if Azure cannot be reached
    client = CosmosClient(address, credential=key, connection_timeout=5, retry_connect=1)
    container = client.get_database_client("warehouse").get_container_client("products")

    # Ask only for the fields that the dashboard shows
    query = """
        SELECT c.product_id, c.category, c.section_id, c.primary_metric,
               c.secondary_metric, c.target_label, c.event_timestamp
        FROM c
    """
    items = container.query_items(query, enable_cross_partition_query=True)
    return pd.DataFrame(list(items)), datetime.now().strftime("%H:%M:%S")


@st.cache_data
def load_from_parquet():
    """Return the same records from the file on this computer, and the time they were read."""
    return pd.read_parquet(SAVED_COPY), datetime.now().strftime("%H:%M:%S")


def load_records(source):
    """Load from the chosen source. If Cosmos DB fails, use the saved copy instead."""
    if source == COSMOS:
        try:
            records, loaded_at = load_from_cosmos()
            return records, loaded_at, COSMOS
        # AzureError covers connection, sign-in and query problems. ValueError means .env is not filled in.
        except (AzureError, ValueError) as error:
            # Show only the type of error, because the full message could hold account details
            st.warning(
                f"Cosmos DB could not be reached ({type(error).__name__}). "
                "Showing the saved copy instead."
            )
    records, loaded_at = load_from_parquet()
    return records, loaded_at, PARQUET


# ---------- Step 2: draw the charts ----------

def draw_order_times(records):
    """Show how order fulfilment times are spread, in groups of 30 seconds."""
    chart = (
        alt.Chart(records)
        .mark_bar(color=BAR_COLOUR, cornerRadiusEnd=4)
        .encode(
            x=alt.X(
                "secondary_metric:Q",
                bin=alt.Bin(step=30),
                title="Order fulfilment time (seconds)",
            ),
            y=alt.Y("count():Q", title="Number of records", axis=alt.Axis(tickMinStep=1)),
            tooltip=[
                alt.Tooltip("secondary_metric:Q", bin=alt.Bin(step=30), title="Seconds"),
                alt.Tooltip("count():Q", title="Records"),
            ],
        )
        .properties(height=340)
    )
    st.altair_chart(chart, width="stretch")


def find_lowest_stock(records):
    """Return the 10 records with the least stock, with a label for each one."""
    # Product and warehouse settle ties, so the same 10 always appear
    lowest = records.sort_values(["primary_metric", "product_id", "category"]).head(10).copy()
    lowest["label"] = (
        lowest["product_id"] + " in " + lowest["category"] + ", section " + lowest["section_id"]
    )
    return lowest


def draw_lowest_stock(lowest):
    """Show the 10 lowest-stock products as bars, with the number of units beside each."""
    # Give the chart the exact order, lowest stock first. Without this list, the bars kept
    # their old order when the warehouse filter changed.
    order = list(lowest["label"])
    base = alt.Chart(lowest).encode(
        x=alt.X(
            "primary_metric:Q", title="Current stock (units)", axis=alt.Axis(tickMinStep=1)
        ),
        y=alt.Y("label:N", sort=order, title=None, axis=alt.Axis(labelLimit=220)),
        tooltip=[
            alt.Tooltip("label:N", title="Product"),
            alt.Tooltip("primary_metric:Q", title="Stock (units)"),
            alt.Tooltip("secondary_metric:Q", title="Order time (seconds)"),
            alt.Tooltip("event_timestamp:N", title="Recorded at"),
        ],
    )
    bars = base.mark_bar(color=BAR_COLOUR, cornerRadiusEnd=4)
    # "gray" can be read on both the light and the dark theme
    numbers = base.mark_text(align="left", dx=5, color="gray").encode(text="primary_metric:Q")
    st.altair_chart((bars + numbers).properties(height=340), width="stretch")


# ---------- Step 3: build the page ----------

def main():
    st.set_page_config(page_title="Warehouse stock dashboard", layout="wide")
    st.title("Warehouse stock dashboard")

    # The controls sit on the left
    with st.sidebar:
        warehouse = st.selectbox("Warehouse", ["All", "W1", "W2", "W3"])
        source = st.radio("Data source", [COSMOS, PARQUET])

        # Clearing the cache makes the next load read the data again
        if st.button("Reload data"):
            st.cache_data.clear()

    records, loaded_at, used_source = load_records(source)

    # Filter in memory, so changing the warehouse costs no Request Units
    if warehouse != "All":
        records = records[records["category"] == warehouse]

    st.caption(
        f"Source: {used_source}, read at {loaded_at}. Latest record for each product in each "
        "warehouse, using original Kaggle values from January 2024."
    )

    # Three headline numbers. The median is the middle value, so extremes do not distort it.
    left, middle, right = st.columns(3)
    left.metric("Product records", len(records))
    middle.metric("Median order time", f"{records['secondary_metric'].median():.0f} seconds")
    # Target is 1 when stock is lower than demand
    right.metric("Stock below demand", f"{records['target_label'].mean():.0%} of records")

    left, right = st.columns(2)
    with left:
        st.subheader("Order fulfilment times")
        draw_order_times(records)
    with right:
        st.subheader("10 lowest-stock products")
        lowest = find_lowest_stock(records)
        draw_lowest_stock(lowest)

    # The same 10 products as a table, with units in the headings
    with st.expander("See the 10 lowest-stock products as a table"):
        table = lowest[
            ["product_id", "category", "section_id", "primary_metric", "secondary_metric"]
        ]
        table.columns = [
            "Product", "Warehouse", "Section", "Stock (units)", "Order time (seconds)"
        ]
        st.dataframe(table, hide_index=True, width="stretch")


main()
