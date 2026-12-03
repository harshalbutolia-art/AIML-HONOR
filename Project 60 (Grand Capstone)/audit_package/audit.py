from pyspark.sql import functions as F


class DataAuditError(Exception):
    """Custom exception for data quality failures."""
    pass


def audit_dataframe(df):
    """
    Perform data quality checks on a PySpark DataFrame.
    """

    required_columns = [
        "customer_id",
        "age",
        "income",
        "transaction_amount",
        "fraud"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise DataAuditError(
            f"Missing required columns: {missing_columns}"
        )

    total_rows = df.count()

    null_counts = df.select([
        F.sum(
            F.col(column).isNull().cast("int")
        ).alias(column)
        for column in required_columns
    ]).first().asDict()

    duplicate_count = (
        total_rows - df.dropDuplicates().count()
    )

    invalid_amounts = df.filter(
        F.col("transaction_amount") < 0
    ).count()

    report = {
        "total_rows": total_rows,
        "null_counts": null_counts,
        "duplicate_rows": duplicate_count,
        "invalid_transaction_amounts": invalid_amounts
    }

    return report
