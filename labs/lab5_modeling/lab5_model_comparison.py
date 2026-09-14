"""
Lab 5 — Regression and Machine Learning Models for Biomass Prediction

Fits and compares three models predicting DRY biomass (kg/ha) from structural and
spectral covariates, and reports RMSE, MAE, R², and bias for each.

Two data sources:
  (default) data/synthetic/forage_biomass_synthetic.csv — the structural dataset
            (delta_h, NDVI, ...) with deliberate QA errors (see data/README.md).
  (--from-lab4) labs/lab4_field_spectral_join/output/model_ready.csv — the REAL joined
            table you built in Lab 4 (biomass + indices per plot). This is the cumulative
            path: Lab 4's output flows straight into Lab 5 with no manual editing.

Run:
    python labs/lab5_modeling/lab5_model_comparison.py
    python labs/lab5_modeling/lab5_model_comparison.py --from-lab4
"""
import argparse
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# XGBoost is optional; fall back gracefully if not installed
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except Exception:
    HAS_XGB = False

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "synthetic" / "forage_biomass_synthetic.csv"
LAB4 = ROOT / "labs" / "lab4_field_spectral_join" / "output" / "model_ready.csv"

def load_and_clean(path):
    df = pd.read_csv(path)
    # --- basic QA/QC (mirrors Lab 1 / Lab 3) ---
    df = df[(df["ndvi"] >= 0) & (df["ndvi"] <= 1)]            # drop impossible NDVI
    # flag/mend the mm-vs-cm unit error: delta_h far above physical range -> divide by 10
    med = df["delta_h_cm"].median()
    df.loc[df["delta_h_cm"] > 8 * med, "delta_h_cm"] /= 10.0
    df = df.dropna(subset=["dry_biomass_kg_ha"])              # drop missing target
    return df

def metrics(y_true, y_pred):
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    bias = float(np.mean(y_pred - y_true))                   # mean bias error (MBE)
    return rmse, mae, r2, bias

def main():
    ap = argparse.ArgumentParser(description="Lab 5 — model comparison")
    ap.add_argument("--from-lab4", action="store_true",
                    help="use the real joined table built in Lab 4 instead of the synthetic set")
    args = ap.parse_args()

    if args.from_lab4:
        if not LAB4.exists():
            raise SystemExit(f"Lab 4 output not found: {LAB4}\n"
                             "Run Lab 4 first: python labs/lab4_field_spectral_join/lab4_join.py")
        df = pd.read_csv(LAB4)
        feature_cols = ["NDVI", "GNDVI", "SAVI", "NDRE"]
        X = df[feature_cols].copy()
        y = df["dry_biomass_kg_ha"].values
        print(f"Data: Lab 4 joined table ({len(df)} plots) — spectral indices only\n")
    else:
        df = load_and_clean(DATA)
        # one-hot encode species so a single model can span crops
        X = pd.get_dummies(
            df[["delta_h_cm", "ndvi", "veg_coverage_pct", "tmax_c",
                "harvest_interval_days", "species"]],
            columns=["species"], drop_first=True,
        )
        y = df["dry_biomass_kg_ha"].values
        print(f"Data: synthetic structural set ({len(df)} rows)\n")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=7
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=400, random_state=7),
    }
    if HAS_XGB:
        models["XGBoost"] = XGBRegressor(
            n_estimators=400, max_depth=3, learning_rate=0.05,
            subsample=0.9, random_state=7, verbosity=0,
        )
    else:
        print("(xgboost not installed — skipping; `pip install xgboost` to enable)\n")

    print(f"{'Model':<20}{'RMSE':>10}{'MAE':>10}{'R2':>8}{'Bias':>10}")
    print("-" * 58)
    cv = KFold(n_splits=5, shuffle=True, random_state=7)
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        rmse, mae, r2, bias = metrics(y_test, pred)
        cv_r2 = cross_val_score(model, X, y, cv=cv, scoring="r2").mean()
        print(f"{name:<20}{rmse:>10.0f}{mae:>10.0f}{r2:>8.2f}{bias:>10.0f}   (5-fold CV R2={cv_r2:.2f})")

    print("\nInterpretation prompts:")
    print(" - Does the highest test-R2 model also have the best CV R2? If not, why?")
    print(" - Which covariate does the Random Forest rank most important? (model.feature_importances_)")
    print(" - Is bias near zero, or does a model systematically over/under-predict?")
    if args.from_lab4:
        print(" - This run used ONLY spectral indices (no canopy height). Compare its R2 to")
        print("   the synthetic run that includes delta_h. What does structure add?")

if __name__ == "__main__":
    main()
