import numpy as np
import pandas as pd

import patsy
import statsmodels.api as sm
import statsmodels.formula.api as smf

from statsmodels.stats.diagnostic import het_breuschpagan
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score


# -----------------------------------
# 1. Create Sample Enterprise Dataset
# -----------------------------------

np.random.seed(42)

data = pd.DataFrame({
    "ad_spend": np.random.uniform(1000, 10000, 100),
    "price": np.random.uniform(100, 1000, 100),
    "region": np.random.choice(
        ["North", "South", "East", "West"], 100
    )
})

data["sales"] = (
    500
    + 2 * data["ad_spend"]
    - 0.5 * data["price"]
    + np.random.normal(0, 500, 100)
)


# -----------------------------------
# 2. Patsy Formula and Design Matrices
# -----------------------------------

formula = (
    "sales ~ ad_spend * price "
    "+ bs(ad_spend, df=4) "
    "+ C(region)"
)

y, X = patsy.dmatrices(
    formula,
    data=data,
    return_type="dataframe"
)

print("\nPatsy Design Matrix:")
print(X.head())


# -----------------------------------
# 3. Statistical Model Using OLS
# -----------------------------------

model = sm.OLS(y, X).fit()

print("\nOLS Regression Results:")
print(model.summary())


# -----------------------------------
# 4. Hypothesis Testing
# -----------------------------------

print("\nHypothesis Test:")

hypothesis = model.f_test("ad_spend = 0")

print(hypothesis)


# -----------------------------------
# 5. Residual Diagnostics
# -----------------------------------

residuals = model.resid

print("\nResidual Mean:")
print(residuals.mean())

print("\nBreusch-Pagan Test:")

bp_test = het_breuschpagan(residuals, X)

print("LM Statistic:", bp_test[0])
print("P-value:", bp_test[1])


# -----------------------------------
# 6. Scikit-learn Pipeline
# -----------------------------------

X_ml = data[["ad_spend", "price", "region"]]
y_ml = data["sales"]

numerical_features = ["ad_spend", "price"]
categorical_features = ["region"]


# Numerical preprocessing
numerical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("scaler", StandardScaler())
])


# Categorical preprocessing
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])


# Combine preprocessing
preprocessor = ColumnTransformer([
    ("num", numerical_pipeline, numerical_features),
    ("cat", categorical_pipeline, categorical_features)
])


# Complete Machine Learning Pipeline
ml_pipeline = Pipeline([
    ("preprocessing", preprocessor),
    ("model", LinearRegression())
])


# Split data before training
X_train, X_test, y_train, y_test = train_test_split(
    X_ml,
    y_ml,
    test_size=0.2,
    random_state=42
)


# Train model
ml_pipeline.fit(X_train, y_train)


# Predictions
predictions = ml_pipeline.predict(X_test)


# Evaluation
print("\nScikit-learn Model Evaluation:")

print("Mean Squared Error:",
      mean_squared_error(y_test, predictions))

print("R2 Score:",
      r2_score(y_test, predictions))


print("\nUnit II completed successfully!")