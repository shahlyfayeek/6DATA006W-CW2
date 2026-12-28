"""Checks that Python, Java, Spark and Delta Lake work together on this computer.

The three rows below are made-up test data. They are not from Kaggle.
"""

import platform
from importlib.metadata import version
from pathlib import Path

from spark_session import create_spark

TEST_TABLE = "/tmp/bda_cw2_delta_test"
OUTPUT_FILE = Path("docs/evidence/0.3_environment_test.txt")


def main():
    spark = create_spark("Environment test")

    # Make a tiny table with three made-up rows
    test_rows = [(1, "bronze"), (2, "silver"), (3, "gold")]
    test_data = spark.createDataFrame(test_rows, "id INT, layer STRING")

    # Save it as a Delta table. "overwrite" lets us run this test again and again.
    test_data.write.format("delta").mode("overwrite").save(TEST_TABLE)

    # Read it back from disk to prove that saving really worked
    saved_data = spark.read.format("delta").load(TEST_TABLE).orderBy("id")
    saved_rows = [(row.id, row.layer) for row in saved_data.collect()]

    # The test passes only if we get back exactly the rows we saved
    passed = saved_rows == test_rows

    # Ask Spark which Java version it is running on
    java_version = spark.sparkContext._jvm.System.getProperty("java.version")

    # Build one clean summary for the screen and for the evidence folder
    lines = [
        "=" * 50,
        "ENVIRONMENT TEST: PySpark + Delta Lake",
        "=" * 50,
        f"Python       {platform.python_version()}",
        f"Java         {java_version}",
        f"PySpark      {spark.version}",
        f"Delta Lake   {version('delta-spark')}",
        "",
        f"Rows written     {len(test_rows)}",
        f"Rows read back   {len(saved_rows)}",
        *[f"   {row_id}  {layer}" for row_id, layer in saved_rows],
        "",
        f"RESULT: {'PASSED' if passed else 'FAILED'}",
        "=" * 50,
    ]
    summary = "\n".join(lines)
    print("\n" + summary)
    OUTPUT_FILE.write_text(summary + "\n")

    spark.stop()

    # Stop with an error if the test failed, so a failure cannot be missed
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
