"""Повторяет пайплайн Azure ML Designer для Cirrhosis в Python.

Зачем: заранее знать, какие цифры должен показать Azure на каждом шаге
(строки, колонки, пропуски, статистика, выбросы, важность признаков),
и потом сверить с тем, что получилось в Azure.

Запуск из корня проекта:
    .venv/bin/python analysis/pipeline_check.py > analysis/output.txt

Цифры Azure могут немного отличаться (другие формулы SD, skewness,
kurtosis, Chi-squared). Для отчёта берём цифры из Azure.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import warnings

from scipy.stats import chi2_contingency
from sklearn.feature_selection import mutual_info_classif

warnings.filterwarnings("ignore")

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)

DATA = Path(__file__).resolve().parent.parent / "data" / "cirrhosis.csv"

NUMERIC = ["Age", "Bilirubin", "Cholesterol", "Albumin", "Copper", "Alk_Phos",
           "SGOT", "Tryglicerides", "Platelets", "Prothrombin"]
MEDIAN_COLS = ["Cholesterol", "Tryglicerides", "Copper", "Alk_Phos", "SGOT",
               "Platelets", "Prothrombin"]
Z_LIMIT = 3.29
# Гипотеза (Dickson et al., 1989): смерть предсказывают Age, Bilirubin, Albumin, Prothrombin, Edema.
# Выбросы в числовых признаках гипотезы удаляем (как на уроке), в остальных ограничиваем порогом.
HYPOTHESIS = ["Bilirubin", "Albumin", "Prothrombin"]
OTHER_CLIP = ["Cholesterol", "Copper", "Alk_Phos", "SGOT", "Tryglicerides"]


def header(title):
    print("\n" + "=" * 80 + f"\n{title}\n" + "=" * 80)


def shape(df, label):
    print(f"[{label}] строк: {len(df)}, колонок: {df.shape[1]}")


def summarize(df):
    """Аналог Summarize Data: числовые и категориальные колонки."""
    rows = []
    for c in df.columns:
        s = df[c]
        r = {"Feature": c, "Count": s.notna().sum(), "Missing": s.isna().sum(),
             "Reliability": round(1 - s.isna().mean(), 2), "Unique": s.nunique()}
        if pd.api.types.is_numeric_dtype(s):
            r.update(Min=s.min(), Max=s.max(), Mean=round(s.mean(), 2),
                     SD=round(s.std(), 2), Median=s.median(),
                     Skew=round(s.skew(), 2), Kurt=round(s.kurt(), 2))
        else:
            r.update(Mode=s.mode().iloc[0])
        rows.append(r)
    return pd.DataFrame(rows).set_index("Feature")


def zscore(s):
    return (s - s.mean()) / s.std(ddof=0)


# ---------------------------------------------------------------- 0. Загрузка
header("0. Dataset (cirrhosis.csv)")
df = pd.read_csv(DATA)
shape(df, "исходный")
print("Типы pandas:", df.dtypes.astype(str).value_counts().to_dict())
print("Строковые колонки:", list(df.select_dtypes("object").columns))
print("Status:", df["Status"].value_counts().to_dict())

# ---------------------------------------------------------- 1. Summarize Data
header("1. Summarize Data (сырые данные)")
summ = summarize(df)
num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
print(summ.loc[num_cols, ["Count", "Missing", "Reliability", "Min", "Max",
                          "Mean", "SD", "Median", "Skew", "Kurt"]])
print()
cat_cols = [c for c in df.columns if c not in num_cols]
print(summ.loc[cat_cols, ["Count", "Missing", "Reliability", "Unique", "Mode"]])
for c in cat_cols + ["Stage"]:
    print(f"  {c}: {df[c].value_counts(dropna=False).to_dict()}")
print("\nКолонок с пропусками:", int((df.isna().sum() > 0).sum()),
      "| reliability от", summ["Reliability"].min(), "до", summ["Reliability"].max())
print("Возраст в годах: min %.1f, max %.1f, mean %.1f" % tuple(
    x / 365.25 for x in (df.Age.min(), df.Age.max(), df.Age.mean())))
print("\nКандидаты в выбросы (|z| > 3.29, сырые данные, без пропусков):")
print({c: int((zscore(df[c].dropna()).abs() > Z_LIMIT).sum()) for c in NUMERIC})

# Порядок ниже — как на холсте в Azure (14.12.2026).
# ---------------------------------------------- 2. Edit Metadata #1: Status
header("2. Edit Metadata #1: Status → Categorical")
df["Status"] = df["Status"].astype("category")
print("Status:", df["Status"].dtype)

# ---------------------------------------- 3. Convert to Indicator Values
header("3. Convert to Indicator Values: Status → Status-C / Status-CL / Status-D")
dummies = pd.get_dummies(df["Status"], prefix="Status", prefix_sep="-").astype(int)
df = pd.concat([df.drop(columns="Status"), dummies], axis=1)
shape(df, "после Convert to Indicator Values")
print(dummies.sum().to_dict())

# ------------------------------------------- 4. Select Columns (один модуль)
DROP = ["ID", "N_Days", "Drug", "Ascites", "Hepatomegaly", "Spiders", "Status-C", "Status-CL"]
header("4. Select Columns in Dataset: убрать " + ", ".join(DROP))
df = df.drop(columns=DROP)
shape(df, "после Select Columns")
print("Колонки:", list(df.columns))

# ------------------------------------- 5. Clean Missing Data #1: медиана
header("5. Clean Missing Data #1: 7 числовых → Replace with median (по 418 строкам)")
for c in MEDIAN_COLS:
    n, med = df[c].isna().sum(), df[c].median()
    print(f"  {c:14s} пропусков {n:3d} ({100 * n / len(df):.0f}%) → медиана {med}")
    df[c] = df[c].fillna(med)
shape(df, "после Clean Missing #1")
print("Пропусков осталось:", df.isna().sum()[lambda s: s > 0].to_dict())

# --------------------------------------- 6. Clean Missing Data #2: Stage → удалить
header("6. Clean Missing Data #2: Stage → Remove entire row")
removed = df[df["Stage"].isna()]
print("Удаляемые строки, Status-D:", removed["Status-D"].value_counts().to_dict())
df = df[df["Stage"].notna()].reset_index(drop=True)
shape(df, "после Clean Missing #2")
print("Пропусков осталось:", int(df.isna().sum().sum()))

# ---------------------------------------------- 7. Edit Metadata #2: Sex, Edema
header("7. Edit Metadata #2: Sex, Edema → Categorical")
for c in ["Sex", "Edema"]:
    df[c] = df[c].astype("category")
print(df.dtypes.astype(str).to_dict())

# ---------------------------------------------- 8. Edit Metadata #3: Died
header("8. Edit Metadata #3: Status-D → Died, Categorical")
df = df.rename(columns={"Status-D": "Died"})
print("Died:", df["Died"].value_counts().to_dict(),
      "| доля умерших: %.1f%%" % (100 * df["Died"].mean()))
shape(df, "после Edit Metadata #3")
print("Колонки:", list(df.columns))

# ---------------------------------------------- 9. Normalize Data
header("9. Normalize Data (ZScore) — только признаки с выбросами")
z_all = (df[NUMERIC] - df[NUMERIC].mean()) / df[NUMERIC].std(ddof=0)
z_all_sample = (df[NUMERIC] - df[NUMERIC].mean()) / df[NUMERIC].std()
counts = (z_all.abs() > Z_LIMIT).sum()
print("Значений |z| > 3.29 по признакам (SD генеральной / выборочной):")
for c in NUMERIC:
    print(f"  {c:14s} {int(counts[c]):3d} / {int((z_all_sample[c].abs() > Z_LIMIT).sum()):3d}"
          f"   (max |z| = {z_all[c].abs().max():.2f})")
to_norm = [c for c in NUMERIC if counts[c] > 0]
print("Нормализуем:", to_norm)
print("Не нормализуем (выбросов нет):", [c for c in NUMERIC if c not in to_norm])
outlier_rows = (z_all[to_norm].abs() > Z_LIMIT).any(axis=1)
print(f"Строк хотя бы с одним выбросом: {outlier_rows.sum()} из {len(df)}")
print("Доля умерших: среди строк с выбросами %.0f%%, в остальных %.0f%%" % (
    100 * df.loc[outlier_rows, "Died"].mean(), 100 * df.loc[~outlier_rows, "Died"].mean()))
print("Если бы удаляли строки по всем признакам, как на уроке: всего удалено",
      6 + int(outlier_rows.sum()), "из 418 (%.1f%%) — больше лимита" % (100 * (6 + outlier_rows.sum()) / 418))
df[to_norm] = z_all[to_norm]

# ------------------------------ 10. Clip Values #1 (Missing) + Clean Missing #3
header("10. Clip Values #1 (признаки гипотезы → Missing) + Clean Missing Data #3 (Remove entire row)")
print("Числовые признаки гипотезы:", HYPOTHESIS, "| в Age выбросов нет, его не трогаем")
hyp_out = (df[HYPOTHESIS].abs() > Z_LIMIT)
print("Выбросов по признакам:", hyp_out.sum().to_dict())
rm = hyp_out.any(axis=1)
print(f"Удаляем строк: {rm.sum()} | умерших среди них: {int(df.loc[rm, 'Died'].sum())} "
      f"({100 * df.loc[rm, 'Died'].mean():.0f}%)")
df = df[~rm].reset_index(drop=True)
shape(df, "после удаления выбросов")
print(f"Всего удалено с начала: {418 - len(df)} из 418 ({100 * (418 - len(df)) / 418:.1f}%)")
print("Died:", df["Died"].value_counts().to_dict(), "| доля умерших: %.1f%%" % (100 * df["Died"].mean()))

# ---------------------------------------------- 11. Clip Values #2 (Threshold)
header("11. Clip Values #2: остальные признаки, ±3.29 → Threshold")
before = df[OTHER_CLIP].copy()
df[OTHER_CLIP] = df[OTHER_CLIP].clip(lower=-Z_LIMIT, upper=Z_LIMIT)
changed = (before != df[OTHER_CLIP]).sum()
print("Заменено значений:", changed.to_dict(), "| всего:", int(changed.sum()),
      "| в строках:", int((before != df[OTHER_CLIP]).any(axis=1).sum()))
shape(df, "после Clip Values #2")

# ---------------------------------------------- 12. Summarize после подготовки
header("12. Summarize Data (подготовленные данные)")
s2 = summarize(df)
print(s2[["Count", "Missing", "Min", "Max", "Mean", "SD", "Median", "Skew", "Kurt", "Unique"]])

# -------------------------------------- 13. Filter Based Feature Selection
header("13. Feature selection (приблизительно; в Azure цифры будут другие)")
X = df.drop(columns="Died").copy()
y = df["Died"]
for c in ["Sex", "Edema"]:
    X[c] = X[c].cat.codes
# Chi-squared по таблице сопряжённости: числовые признаки делим на 10 квантильных групп
chi, p = [], []
for c in X.columns:
    groups = pd.qcut(X[c], 10, duplicates="drop") if c in NUMERIC else X[c]
    stat, pval, _, _ = chi2_contingency(pd.crosstab(groups, y))
    chi.append(stat)
    p.append(pval)
chi, p = np.array(chi), np.array(p)
mi = mutual_info_classif(X, y, discrete_features=[c in ("Sex", "Edema", "Stage") for c in X.columns],
                         random_state=0)
point_biserial = X.corrwith(y)
res = pd.DataFrame({"ChiSq": chi.round(1), "p": p.round(4), "MutualInfo": mi.round(3),
                    "r с Died": point_biserial.round(2)}, index=X.columns)
res = res.sort_values("MutualInfo", ascending=False)
print(res)
print("\nТоп-8 по Mutual Information:", list(res.index[:8]))
print("Топ-8 по Chi-squared:", list(res.sort_values("ChiSq", ascending=False).index[:8]))
