"""Starts Spark with Delta Lake switched on. Every Phase 1 notebook uses this file."""

import os
import sys

from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession

# Where Homebrew installs Java 17 on this Mac
HOMEBREW_JAVA_17 = "/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"


def create_spark(app_name):
    """Return a Spark session that runs on this computer and can use Delta tables."""

    # Spark runs on Java, so tell it where Java 17 is.
    # setdefault only fills this in if JAVA_HOME has not been set already.
    os.environ.setdefault("JAVA_HOME", HOMEBREW_JAVA_17)

    # Spark starts extra Python processes, called workers, to help with the work.
    # Make them use the same Python as this script, because Spark stops with
    # PYTHON_VERSION_MISMATCH if the two versions differ.
    os.environ["PYSPARK_PYTHON"] = sys.executable

    # Use this computer's own address, so Spark does not need the Wi-Fi network
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

    # Describe the Spark session we want:
    # - local[*] runs Spark on this computer using every processor core
    # - the host settings keep Spark's internal traffic on this computer
    # - the time zone is fixed so timestamps are the same on any computer
    # - progress bars are switched off so notebook output stays clean
    # - the last two settings switch on Delta Lake's commands and table format
    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.ui.showConsoleProgress", "false")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
    )

    # Add the Delta Lake Java files that match our delta-spark version, then start Spark
    spark = configure_spark_with_delta_pip(builder).getOrCreate()

    # Only show errors, so the useful output is easy to read
    spark.sparkContext.setLogLevel("ERROR")
    return spark
