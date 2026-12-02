import numpy as np
import pandas as pd
import h5py
import matplotlib.pyplot as plt
import seaborn as sns
from numba import njit, prange


# -----------------------------------------
# 1. Create Structured NumPy Array
# -----------------------------------------

data_type = [
    ("customer_id", "i4"),
    ("sales", "f8"),
    ("quantity", "i4")
]

data = np.array([
    (1, 5000, 5),
    (2, 3000, 3),
    (3, 7000, 7),
    (4, 2000, 2),
    (5, 6000, 6)
], dtype=data_type)

print("Structured Array:")
print(data)


# -----------------------------------------
# 2. Store Data Using NumPy Memmap
# -----------------------------------------

memmap_data = np.memmap(
    "sales_data.dat",
    dtype=data.dtype,
    mode="w+",
    shape=data.shape
)

memmap_data[:] = data[:]
memmap_data.flush()

print("\nMemmap Data:")
print(memmap_data)


# -----------------------------------------
# 3. Store Data Using HDF5
# -----------------------------------------

with h5py.File("sales_data.h5", "w") as file:

    dataset = file.create_dataset(
        "sales_records",
        data=data,
        chunks=True,
        compression="gzip"
    )

    print("\nHDF5 Dataset:")
    print(dataset[:])


# -----------------------------------------
# 4. Numba JIT Compilation
# -----------------------------------------

@njit(parallel=True)
def calculate_total_sales(sales):

    total = 0.0

    for i in prange(len(sales)):
        total += sales[i]

    return total


sales_values = data["sales"]

total_sales = calculate_total_sales(sales_values)

print("\nTotal Sales:")
print(total_sales)


# -----------------------------------------
# 5. Prepare Data for Visualization
# -----------------------------------------

df = pd.DataFrame(data)

df["profit"] = df["sales"] * 0.20

print("\nSales DataFrame:")
print(df)


# -----------------------------------------
# 6. Six-Panel Diagnostic Report
# -----------------------------------------

fig, axes = plt.subplots(2, 3, figsize=(15, 9))

# Panel 1: Sales Distribution
sns.histplot(
    data=df,
    x="sales",
    kde=True,
    ax=axes[0, 0]
)
axes[0, 0].set_title("Sales Distribution")


# Panel 2: Sales by Customer
sns.barplot(
    data=df,
    x="customer_id",
    y="sales",
    ax=axes[0, 1]
)
axes[0, 1].set_title("Sales by Customer")


# Panel 3: Quantity Distribution
sns.histplot(
    data=df,
    x="quantity",
    ax=axes[0, 2]
)
axes[0, 2].set_title("Quantity Distribution")


# Panel 4: Sales vs Quantity
sns.scatterplot(
    data=df,
    x="quantity",
    y="sales",
    ax=axes[1, 0]
)
axes[1, 0].set_title("Sales vs Quantity")


# Panel 5: Sales Correlation
sns.heatmap(
    df[["sales", "quantity", "profit"]].corr(),
    annot=True,
    ax=axes[1, 1]
)
axes[1, 1].set_title("Correlation Heatmap")


# Panel 6: Profit by Customer
sns.barplot(
    data=df,
    x="customer_id",
    y="profit",
    ax=axes[1, 2]
)
axes[1, 2].set_title("Profit by Customer")


plt.tight_layout()
plt.savefig("diagnostic_report.png")
plt.show()


print("\nUnit IV completed successfully!")