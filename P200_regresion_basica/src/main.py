
from pathlib import Path
import pickle

import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "auto_mpg.csv"
SUBMISSION_DIR = BASE_DIR / "submission"


def main():
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(DATA_PATH)

    X = data.drop(columns="MPG")
    y = data["MPG"]

    categorical_features = ["Cylinders", "Model Year", "Origin"]
    numerical_features = [
        column for column in X.columns
        if column not in categorical_features
    ]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    flexible_numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("polynomial", PolynomialFeatures(degree=2, include_bias=False)),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    features_preprocessor = ColumnTransformer([
        ("numerical", numerical_pipeline, X.columns.tolist())
    ])

    flexible_features_preprocessor = ColumnTransformer([
        ("numerical", flexible_numerical_pipeline, numerical_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    X_train_basic = features_preprocessor.fit_transform(X_train)
    X_test_basic = features_preprocessor.transform(X_test)

    X_train_flexible = flexible_features_preprocessor.fit_transform(X_train)
    X_test_flexible = flexible_features_preprocessor.transform(X_test)

    linear_model = LinearRegression()
    linear_model.fit(X_train_basic, y_train)

    mlp_model = MLPRegressor(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        solver="adam",
        max_iter=2000,
        early_stopping=True,
        random_state=42
    )
    mlp_model.fit(X_train_flexible, y_train)

    predictions_linear = linear_model.predict(X_test_basic)
    predictions_mlp = mlp_model.predict(X_test_flexible)

    results = []

    for name, actual, predicted in [
        ("Linear Regression", y_test, predictions_linear),
        ("MLP Regressor", y_test, predictions_mlp)
    ]:
        results.append({
            "model": name,
            "MAE": mean_absolute_error(actual, predicted),
            "MSE": mean_squared_error(actual, predicted),
            "RMSE": mean_squared_error(actual, predicted) ** 0.5,
            "R2": r2_score(actual, predicted)
        })

    comparison = pd.DataFrame(results)
    comparison.to_csv(
        SUBMISSION_DIR / "model_comparison.csv",
        index=False
    )

    with open(SUBMISSION_DIR / "features_preprocessor.pkl", "wb") as file:
        pickle.dump(features_preprocessor, file)

    with open(
        SUBMISSION_DIR / "flexible_features_preprocessor.pkl", "wb"
    ) as file:
        pickle.dump(flexible_features_preprocessor, file)

    with open(SUBMISSION_DIR / "linear_flexible_model.pkl", "wb") as file:
        pickle.dump(linear_model, file)

    with open(SUBMISSION_DIR / "mlp.pkl", "wb") as file:
        pickle.dump(mlp_model, file)

    print("Modelos entrenados correctamente.")
    print("\nComparación de modelos:")
    print(comparison.to_string(index=False))
    print("\nArchivos guardados en:", SUBMISSION_DIR)


if __name__ == "__main__":
    main()
