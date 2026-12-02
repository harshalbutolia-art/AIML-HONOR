import pandas as pd
from abc import ABC, abstractmethod


# Custom Exception
class DataIngestionError(Exception):
    pass


# Abstract Base Class
class DataSource(ABC):

    @abstractmethod
    def read_data(self):
        pass


# CSV Data Source
class CSVSource(DataSource):

    __slots__ = ["file_path"]

    def __init__(self, file_path):
        self.file_path = file_path

    def read_data(self):
        try:
            return pd.read_csv(self.file_path)
        except Exception as e:
            raise DataIngestionError(f"CSV reading failed: {e}")


# Factory Class
class DataSourceFactory:

    @staticmethod
    def create_source(source_type, file_path):
        if source_type == "csv":
            return CSVSource(file_path)
        else:
            raise DataIngestionError("Unsupported data source")


# Create sample datasets
customers = pd.DataFrame({
    "customer_id": [1, 2, 3, 4],
    "customer_name": ["Amit", "Rahul", "Priya", "Neha"],
    "city": ["Nagpur", "Pune", "Mumbai", "Nagpur"]
})

orders = pd.DataFrame({
    "order_id": [101, 102, 103, 104],
    "customer_id": [1, 2, 3, 4],
    "amount": [5000, 3000, 7000, 2000],
    "category": ["Electronics", "Clothing", "Electronics", "Clothing"]
})


# Save data into CSV files
customers.to_csv("customers.csv", index=False)
orders.to_csv("orders.csv", index=False)


# Ingestion using Factory
customer_source = DataSourceFactory.create_source(
    "csv", "customers.csv"
)

order_source = DataSourceFactory.create_source(
    "csv", "orders.csv"
)

customer_data = customer_source.read_data()
order_data = order_source.read_data()


# Pandas ETL Pipeline
final_data = (
    customer_data
    .merge(order_data, on="customer_id", how="inner")
    .assign(amount=lambda df: df["amount"].astype(float))
    .assign(category=lambda df: df["category"].astype("category"))
    .groupby(["city", "category"], observed=True)
    .agg(total_sales=("amount", "sum"))
    .reset_index()
)


# Reshape Data
pivot_data = final_data.pivot(
    index="city",
    columns="category",
    values="total_sales"
).fillna(0)


print("\nFinal ETL Data:")
print(final_data)

print("\nPivot Table:")
print(pivot_data)

print("\nUnit I completed successfully!")