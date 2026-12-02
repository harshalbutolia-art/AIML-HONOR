# UNIT V: PYSPARK AND DEEP LEARNING

import os
import json
import numpy as np
import pandas as pd

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from audit_package import audit_dataframe

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score

import torch
import torch.nn as nn
from torch.utils.data import TensorDataset

from fastai.data.core import DataLoaders
from fastai.learner import Learner

from tensorflow import keras


# 1. PYSPARK

print("\n========== PYSPARK ==========")

spark = (
    SparkSession.builder
    .appName("GrandCapstone")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("Spark started successfully.")


# 2. CHECK WHEEL

print("\n========== PYTHON WHEEL ==========")

if os.path.exists("dist/enterprise_data_audit-1.0.0-py3-none-any.whl"):
    print("Audit wheel found.")
else:
    print("Audit wheel not found.")


# 3. GENERATE DATA

print("\n========== DATA GENERATION ==========")

np.random.seed(42)

data = pd.DataFrame({
    "customer_id": np.random.randint(1000, 1200, 3000),
    "age": np.random.randint(18, 70, 3000),
    "income": np.random.randint(20000, 150000, 3000),
    "transaction_amount": np.random.uniform(100, 50000, 3000),
    "fraud": np.random.randint(0, 2, 3000)
})

df = spark.createDataFrame(data)

df.show(5)


# 4. DISTRIBUTED ETL

print("\n========== DISTRIBUTED ETL ==========")

processed_df = (
    df.filter(F.col("transaction_amount") > 0)
    .withColumn(
        "income_group",
        F.when(F.col("income") < 50000, "Low")
        .when(F.col("income") < 100000, "Medium")
        .otherwise("High")
    )
    .groupBy("customer_id", "income_group")
    .agg(
        F.count("*").alias("transaction_count"),
        F.avg("transaction_amount").alias("average_amount"),
        F.sum("fraud").alias("fraud_count")
    )
)

processed_df.show(10)


# 5. DATA AUDIT

print("\n========== DATA AUDIT ==========")

audit_report = audit_dataframe(df)

print(json.dumps(audit_report, indent=4))


# 6. CATALYST PLAN

print("\n========== CATALYST EXECUTION PLAN ==========")

processed_df.explain(mode="formatted")

print("Catalyst plan inspected.")


# 7. PREPARE MACHINE LEARNING DATA

print("\n========== DATA PREPARATION ==========")

X, y = make_classification(
    n_samples=2000,
    n_features=10,
    n_informative=7,
    n_redundant=2,
    random_state=42
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

scaler = StandardScaler()

X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

X_train_tensor = torch.tensor(X_train, dtype=torch.float32)
X_test_tensor = torch.tensor(X_test, dtype=torch.float32)

y_train_tensor = torch.tensor(
    y_train.reshape(-1, 1), dtype=torch.float32
)

y_test_tensor = torch.tensor(
    y_test.reshape(-1, 1), dtype=torch.float32
)


# 8. PYTORCH MODEL

print("\n========== PYTORCH MODEL ==========")

class PyTorchModel(nn.Module):

    def __init__(self):
        super().__init__()

        self.layers = nn.Sequential(
            nn.Linear(10, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1)
        )

    def forward(self, x):
        return self.layers(x)


pytorch_model = PyTorchModel()

optimizer = torch.optim.Adam(pytorch_model.parameters(), lr=0.001)
loss_function = nn.BCEWithLogitsLoss()

for epoch in range(10):

    output = pytorch_model(X_train_tensor)
    loss = loss_function(output, y_train_tensor)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    print("PyTorch Epoch:", epoch + 1, "Loss:", round(loss.item(), 4))

torch.save(pytorch_model.state_dict(), "pytorch_model.pth")


# 9. FASTAI MODEL

print("\n========== FASTAI MODEL ==========")

fastai_model = PyTorchModel()

train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
valid_dataset = TensorDataset(X_test_tensor, y_test_tensor)

loaders = DataLoaders.from_dsets(
    train_dataset,
    valid_dataset,
    bs=64,
    num_workers=0
)

learner = Learner(
    loaders,
    fastai_model,
    loss_func=nn.BCEWithLogitsLoss()
)

learner.fit(3, lr=0.001)

torch.save(fastai_model.state_dict(), "fastai_model.pth")

print("FastAI model saved.")


# 10. KERAS MODEL

print("\n========== KERAS MODEL ==========")

keras_model = keras.Sequential([
    keras.layers.Input(shape=(10,)),
    keras.layers.Dense(32, activation="relu"),
    keras.layers.Dense(16, activation="relu"),
    keras.layers.Dense(1, activation="sigmoid")
])

keras_model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=["accuracy"]
)

keras_model.fit(
    X_train,
    y_train,
    epochs=5,
    batch_size=32,
    verbose=1
)

keras_model.save("keras_model.keras")


# 11. ENSEMBLE

print("\n========== ENSEMBLE MODEL ==========")

pytorch_model.eval()
fastai_model.eval()

with torch.no_grad():

    pred1 = torch.sigmoid(
        pytorch_model(X_test_tensor)
    ).numpy().flatten()

    pred2 = torch.sigmoid(
        fastai_model(X_test_tensor)
    ).numpy().flatten()

pred3 = keras_model.predict(X_test, verbose=0).flatten()

ensemble = (pred1 + pred2 + pred3) / 3

final_predictions = (ensemble >= 0.5).astype(int)

accuracy = accuracy_score(y_test, final_predictions)

print("Ensemble Accuracy:", accuracy)


# 12. EXPORT MODELS

print("\n========== MODEL EXPORT ==========")

metadata = {
    "models": ["PyTorch", "FastAI", "Keras"],
    "ensemble_method": "Average probability",
    "accuracy": float(accuracy)
}

with open("ensemble_metadata.json", "w") as file:
    json.dump(metadata, file, indent=4)

print("All models exported successfully.")


# 13. CLOSE SPARK

spark.stop()

print("\nUNIT V COMPLETED")