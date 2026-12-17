"""Заранее считает результаты ML для Cirrhosis (шаги 14+), чтобы сверить с Azure.

Берёт подготовленные данные из pipeline_check.py (400 строк, после шага 11),
оставляет 8 признаков из Azure Feature Selection + Died и сравнивает
Two-Class Logistic Regression и Two-Class Boosted Decision Tree.

Запуск из корня проекта:
    .venv/bin/python analysis/ml_check.py > analysis/ml_output.txt

Azure разобьёт строки по-своему (другой генератор случайных чисел),
поэтому точные цифры будут другими. Смотрим на порядок величин и на то,
какая модель лучше в среднем по многим разбиениям.
"""
import contextlib
import io
import runpy
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")

# Подготовленные данные: тихо запускаем pipeline_check.py и берём его df
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).with_name("pipeline_check.py")))
df = g["df"]

# 8 признаков, выбранных в Azure (шаг 13)
FEATURES = ["Bilirubin", "Prothrombin", "Copper", "Stage", "Albumin", "Edema", "Age", "SGOT"]
X = df[FEATURES].copy()
X["Edema"] = X["Edema"].astype(str)
X = pd.get_dummies(X, columns=["Edema"], drop_first=True, dtype=float)  # Azure делает это сам
y = df["Died"].astype(int)
print(f"Данные: {len(df)} строк, признаки: {FEATURES}")
print(f"Died: {y.value_counts().to_dict()} | доля умерших {100 * y.mean():.1f}%")

# Настройки по умолчанию в Azure:
# Logistic Regression: L1 = L2 = 1 (у sklearn только L2, C = 1)
# Boosted Decision Tree: 20 leaves, min 10 samples per leaf, learning rate 0.2, 100 trees
MODELS = {
    "Logistic Regression": lambda: LogisticRegression(C=1.0, max_iter=1000),
    "Boosted Decision Tree": lambda: GradientBoostingClassifier(
        n_estimators=100, learning_rate=0.2, max_leaf_nodes=20, min_samples_leaf=10,
        random_state=0),
}


def metrics(y_true, prob, thr=0.5):
    pred = (prob >= thr).astype(int)
    return {
        "Accuracy": accuracy_score(y_true, pred),
        "Precision": precision_score(y_true, pred, zero_division=0),
        "Recall": recall_score(y_true, pred),
        "F1": f1_score(y_true, pred),
        "AUC": roc_auc_score(y_true, prob),
    }


# ---------------------------------------------------------------- одно разбиение 75/25
print("\n=== Одно разбиение 75/25, stratified по Died, seed 123 ===")
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=123)
print(f"Train: {len(ytr)} строк (умерших {ytr.sum()}), Test: {len(yte)} строк (умерших {yte.sum()})")
for name, make in MODELS.items():
    m = make().fit(Xtr, ytr)
    tr = metrics(ytr, m.predict_proba(Xtr)[:, 1])
    te = metrics(yte, m.predict_proba(Xte)[:, 1])
    tn, fp, fn, tp = confusion_matrix(yte, (m.predict_proba(Xte)[:, 1] >= 0.5).astype(int)).ravel()
    print(f"\n{name}")
    print("  Test :", {k: round(v, 3) for k, v in te.items()})
    print("  Train:", {k: round(v, 3) for k, v in tr.items()}, "← сравнить с test: overfitting?")
    print(f"  Confusion matrix (test): TP {tp}, FN {fn}, FP {fp}, TN {tn}")

# ---------------------------------------------------------------- 50 разбиений
print("\n=== Среднее по 50 случайным разбиениям 75/25 (насколько результат зависит от разбиения) ===")
rows = []
for seed in range(50):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=seed)
    for name, make in MODELS.items():
        m = make().fit(Xtr, ytr)
        r = metrics(yte, m.predict_proba(Xte)[:, 1])
        r["Train AUC"] = roc_auc_score(ytr, m.predict_proba(Xtr)[:, 1])
        r["Model"] = name
        rows.append(r)
res = pd.DataFrame(rows).groupby("Model")
print(res.mean().round(3))
print("\nSD:")
print(res.std().round(3))

# ---------------------------------------------------------------- порог
print("\n=== Logistic Regression: влияние порога (среднее по 50 разбиениям) ===")
thr_rows = []
for seed in range(50):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=seed)
    prob = MODELS["Logistic Regression"]().fit(Xtr, ytr).predict_proba(Xte)[:, 1]
    for thr in (0.3, 0.4, 0.5):
        r = metrics(yte, prob, thr)
        r["Threshold"] = thr
        thr_rows.append(r)
print(pd.DataFrame(thr_rows).groupby("Threshold").mean().drop(columns="AUC").round(3))

# ---------------------------------------------------------------- веса LR
print("\n=== Logistic Regression на всех 400 строках: веса (признаки в z-score, кроме Stage/Edema) ===")
m = MODELS["Logistic Regression"]().fit(X, y)
coef = pd.Series(m.coef_[0], index=X.columns).sort_values(key=np.abs, ascending=False)
print(coef.round(3))
print("Unscaled: Age, Stage. Age в днях → вес на 1 год = вес × 365.25:",
      round(coef.get("Age", np.nan) * 365.25, 3))

# ---------------------------------------------------------------- baseline
print(f"\nBaseline «все живы»: Accuracy = {1 - y.mean():.3f}, Recall = 0 → Accuracy одна не годится")
