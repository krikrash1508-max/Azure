# House Sales in King County, USA: Predicting House Prices with Linear Regression

*Data Mining, class 10 homework (practice). Tool: Azure Machine Learning Designer.*

---

## 1. Objective

The goal is to build a Machine Learning model in Azure ML Designer that predicts the sale price of a house in King County (Washington, USA, including Seattle) from its characteristics. The question has a numeric answer ("How much will this house sell for?"), so this is a **supervised regression** task. The target is `price` in USD, and the algorithm is **Linear Regression**.

Success is measured by two metrics on test data the model has not seen:
- **Mean Absolute Error (MAE)** should be as **low** as possible. It is the average number of dollars by which a prediction misses the real price. For comparison, the example model in the task description had MAE = 167,365 $.
- **Coefficient of Determination (R²)** should be as **high** as possible. It is the share of the variation in house prices that the model explains.

---

## 2. Data exploration

### 2.1 Number of cases and features

The dataset contains **21,613 cases** (house sales) and **21 columns**: 1 target (`price`) and 20 features. The sales took place between **2 May 2014 and 27 May 2015**.

There are no fully duplicated rows. 177 `id` values occur twice: these are the same house sold twice during the period, so they are separate valid sales and were kept.

### 2.2 Feature types

| Type | Columns | Comment |
|---|---|---|
| String (identifiers) | `id`, `date` | Describe the transaction, not the house. Not used in the model. |
| Categorical (stored as numbers) | `zipcode` (70 categories) | Postal code of the area. Must be treated as a category: zipcode 98178 is not "larger" than 98125. |
| Binary | `waterfront` (0/1) | Only 163 houses (0.75%) are on the waterfront. |
| Numeric, discrete / ordinal | `bedrooms`, `bathrooms`, `floors`, `view` (0–4), `condition` (1–5), `grade` (1–13) | Ordered scales or counts. |
| Numeric, continuous | `price` (target), `sqft_living`, `sqft_lot`, `sqft_above`, `sqft_basement`, `sqft_living15`, `sqft_lot15`, `lat`, `long`, `yr_built`, `yr_renovated` | |

In Azure the dataset was imported with `id`, `date` and `zipcode` as String. All other columns are numeric.

Two feature types needed correction:
- `zipcode` is a **wrong type** as a number. It was changed to categorical (Edit Metadata) and then turned into indicator (dummy) columns.
- In `yr_renovated`, the value **0 means "never renovated"** (20,699 houses), not the year 0.

### 2.3 Distribution of features

Descriptive statistics of the raw data (SD = sample standard deviation; skewness and excess kurtosis):

| Feature | Min | Max | Mean | SD | Median | Skewness | Kurtosis |
|---|---|---|---|---|---|---|---|
| **price** | 75,000 | 7,700,000 | 540,088 | 367,127 | 450,000 | 4.02 | 34.58 |
| bedrooms | 0 | 33 | 3.37 | 0.93 | 3 | 1.97 | 49.05 |
| bathrooms | 0 | 8 | 2.11 | 0.77 | 2.25 | 0.51 | 1.28 |
| sqft_living | 290 | 13,540 | 2,080 | 918 | 1,910 | 1.47 | 5.24 |
| sqft_lot | 520 | 1,651,359 | 15,107 | 41,421 | 7,618 | 13.06 | 285.01 |
| floors | 1 | 3.5 | 1.49 | 0.54 | 1.5 | 0.62 | −0.48 |
| waterfront | 0 | 1 | 0.01 | 0.09 | 0 | 11.38 | 127.60 |
| view | 0 | 4 | 0.23 | 0.77 | 0 | 3.40 | 10.89 |
| condition | 1 | 5 | 3.41 | 0.65 | 3 | 1.03 | 0.53 |
| grade | 1 | 13 | 7.66 | 1.18 | 7 | 0.77 | 1.19 |
| sqft_above | 290 | 9,410 | 1,788 | 828 | 1,560 | 1.45 | 3.40 |
| sqft_basement | 0 | 4,820 | 292 | 443 | 0 | 1.58 | 2.71 |
| yr_built | 1900 | 2015 | 1971 | 29.37 | 1975 | −0.47 | −0.66 |
| yr_renovated | 0 | 2015 | 84 | 402 | 0 | 4.55 | 18.70 |
| lat | 47.16 | 47.78 | 47.56 | 0.14 | 47.57 | −0.49 | −0.68 |
| long | −122.52 | −121.32 | −122.21 | 0.14 | −122.23 | 0.88 | 1.05 |
| sqft_living15 | 399 | 6,210 | 1,987 | 685 | 1,840 | 1.11 | 1.60 |
| sqft_lot15 | 651 | 871,200 | 12,768 | 27,304 | 7,620 | 9.51 | 150.73 |

Main observations:
- **The target `price` is strongly right-skewed.** Skewness = 4.02 means most houses are relatively cheap and a long tail of very expensive houses pulls the mean (540,088 $) well above the median (450,000 $). Kurtosis = 34.58 (leptokurtic) means the distribution has much heavier tails than a normal one: there are many extreme prices.
- **Size features are right-skewed too**: `sqft_living` (1.47), and above all `sqft_lot` (13.06) and `sqft_lot15` (9.51), where a few very large plots create extreme values.
- **`view` and `waterfront` are concentrated at 0**: 19,489 houses (90%) have view = 0, and only 163 houses are on the waterfront. These features are rare but describe premium houses.
- **`yr_built` is roughly symmetric** (−0.47): houses were built fairly evenly from 1900 to 2015, with a median of 1975.
- **`grade`** (median 7) and **`condition`** (median 3) are centred in the middle of their scales.

### 2.4 Relationships with the target

Pearson correlation of each numeric feature with `price`:

| Feature | r | Feature | r |
|---|---|---|---|
| sqft_living | .70 | lat | .31 |
| grade | .67 | waterfront | .27 |
| sqft_above | .61 | floors | .26 |
| sqft_living15 | .59 | yr_renovated | .13 |
| bathrooms | .53 | sqft_lot | .09 |
| view | .40 | sqft_lot15 | .08 |
| sqft_basement | .32 | yr_built | .05 |
| bedrooms | .31 | condition | .04 |
| | | long | .02 |

The living area and the quality grade are the strongest single predictors of price. Correlation does not mean causation, and a weak correlation on its own does not make a feature useless (see section 4).

### 2.5 Reliability of the dataset

- **No missing values** in any column, so reliability = 1 for every feature.
- **Data errors and anomalies:**
  - One house has **33 bedrooms** with only 1,620 sqft and 1.75 bathrooms. This is clearly a typing error (most likely 3) and was removed.
  - 13 houses have 0 bedrooms and 10 have 0 bathrooms. These may be studios or unfinished buildings, so they were kept.
- **Redundancy:** `sqft_living = sqft_above + sqft_basement` holds in **100% of rows**, so the two parts carry no new information.
- **Outliers:** extreme values are visible in `price` (max 7.7 M $ against a median of 450,000 $), `sqft_living` (max 13,540), `sqft_lot` and `bedrooms`.
- **Data stability and limitations:** the data covers only one year of sales (2014–2015) in one county. House prices have changed a lot since then, so the model describes that market, not today's prices.

Overall the dataset is **highly reliable**: it is complete, and only one clear error was found.

---

## 3. Data preparation

The order of the modules in the Azure pipeline:

| # | Module | What was done | Why | Result |
|---|---|---|---|---|
| 1 | Summarize Data | Descriptive statistics of the raw data | Data exploration (section 2) | — |
| 2 | Apply Math Operation | `yr_built − 2026`, output mode **Append** | Creates a house-age feature. The value is negative (a house from 1955 → −71), so a higher value means a newer house. | 21,613 × 22 |
| 3 | Select Columns in Dataset | Excluded `id`, `date`, `sqft_above`, `sqft_basement`, `yr_built` | `id`, `date` do not describe the house; `sqft_above` + `sqft_basement` duplicate `sqft_living`; `yr_built` duplicates the new age column | 21,613 × 17 |
| 4 | Edit Metadata | `zipcode` → String, **Make categorical** | Zipcode is an area label, not a quantity | 21,613 × 17 |
| 5 | Clip Values #1 | `price` > **1,747,936** → Missing (ClipPeaks) | Outliers in the target | 326 values |
| 6 | Clip Values #2 | `sqft_living` > **5,102** → Missing | Outliers in the main size feature | 190 values |
| 7 | Clip Values #3 | `bedrooms` > **30** → Missing | The data error (33 bedrooms) | 1 value |
| 8 | Clean Missing Data | Remove entire row where `price`, `sqft_living` or `bedrooms` is missing | Removes the rows marked in steps 5–7 | **21,192 × 17** |
| 9 | Convert to Indicator Values | `zipcode` → 70 binary columns (`zipcode-98001` …), overwrite | Linear Regression needs numbers; each area gets its own price adjustment | **21,192 × 86** |
| 10 | Summarize Data | Statistics after preparation | Check the effect of outlier removal | — |

**Outlier handling.** Outliers were detected with the **Z-score method** using a threshold of **±3.29 SD**, which corresponds to p < .001. The threshold was converted back to the original units so that it could be used as a constant in Clip Values:
- `price`: M + 3.29 · SD = 540,088 + 3.29 × 367,127 = **1,747,936 $**
- `sqft_living`: 2,080 + 3.29 × 918 = **5,102 sqft**

No lower threshold was needed because M − 3.29 · SD is below zero for both features. Clip Values replaced the extreme values with *Missing*, and Clean Missing Data then removed those rows.

Outliers were handled **hypothesis-driven**: only in the target and in its strongest predictor, where extreme values affect the regression line the most. In total **421 rows (1.9%)** were removed, well within the 5–10% limit.

Effect on the target:

| `price` | Before | After |
|---|---|---|
| Rows | 21,613 | 21,192 |
| Max | 7,700,000 | 1,740,000 |
| Mean | 540,088 | 508,003 |
| SD | 367,127 | 264,057 |
| Skewness | 4.02 | 1.49 |
| Kurtosis | 34.58 | 2.92 |

The distribution of `price` is still right-skewed, but much less so, and the extreme tail is gone.

**Steps that were deliberately not used:**
- **Normalize Data.** For Linear Regression (ordinary least squares), scaling the features does not change the predictions, MAE or R²; only the size of the coefficients changes. Normalizing `price` would express MAE in standard deviations instead of dollars, which would make it impossible to compare with the example in the task. The outliers were already handled with Clip Values.
- **Group Data into Bins.** Binning turns exact values into ranges and loses information. A house of 1,100 sqft and one of 1,900 sqft would fall into the same group, although their prices differ.
- **Missing value imputation.** Not needed: the raw data has no missing values.

---

## 4. Feature selection

**Method: knowledge-based selection, checked empirically.** Columns were removed only if they were not properties of the house or if they duplicated another column. All other features were kept.

Removed (5 columns):
- `id`, `date`: identifiers of the sale, not characteristics of the house.
- `sqft_above`, `sqft_basement`: their sum equals `sqft_living` in every row (perfect multicollinearity).
- `yr_built`: replaced by the house-age column from Apply Math Operation. Keeping both would duplicate the same information.

**Why not filter-based selection by Pearson correlation.** Several feature sets were compared (75/25 split, mean of 5 random splits, checked in Python):

| Features used | MAE ($) | R² |
|---|---|---|
| Top-5 by correlation | 161,080 | .545 |
| Top-8 by correlation | 154,534 | .583 |
| All 17 numeric | 126,297 | .693 |
| 15 numeric, outliers removed | 101,389 | .708 |
| **15 numeric + zipcode as category, outliers removed** | **≈ 75,000** | **≈ .83** |

Selecting features by correlation made the model **worse**. Pearson looks at each feature on its own, while regression uses all of them together. For example, `yr_built` alone is almost unrelated to price (r = .05), but for two houses of the same size and grade, the age does make a difference. `zipcode` gave the largest improvement (MAE down by about 25,000 $), because location is one of the main drivers of house prices. Its numeric correlation is meaningless, so Pearson would have missed it entirely.

**Final feature set: 16 features → 85 model inputs.**
- 15 numeric: `bedrooms`, `bathrooms`, `sqft_living`, `sqft_lot`, `floors`, `waterfront`, `view`, `condition`, `grade`, `yr_renovated`, `lat`, `long`, `sqft_living15`, `sqft_lot15`, house age (`yr_built − 2026`)
- 1 categorical: `zipcode`, expanded to 70 indicator columns

Final dataset: **21,192 rows × 86 columns** (85 inputs + `price`).

---

## 5. Model

![Whole pipeline in Azure ML Designer](screenshots/pipeline.png)

*Figure 1. The whole pipeline; all modules completed successfully.*

- **Split Data:** Split Rows, **75% train / 25% test**, randomized split, **random seed = 123**, not stratified. Train = **15,894** rows, test = **5,298** rows.
  - The test set is data the model never sees during training. Measuring the error on it shows how well the model works on new houses, and protects against overfitting.
  - The random seed fixes the random split, so every run gives the same rows and the same metrics (reproducibility).
  - Stratification is used for categorical targets. `price` is numeric, so it is not needed.
- **Linear Regression:** default settings (Ordinary Least Squares, intercept included). The model fits one weight per input, and the predicted price is the sum of the inputs multiplied by their weights. This makes the model simple, fast and easy to interpret.
- **Train Model** (label column `price`) → **Score Model** on the test set → **Evaluate Model**.

![Split Data properties](screenshots/split_data_properties.png)

*Figure 2. Split Data properties.*

---

## 6. Evaluation

![Evaluate Model results](screenshots/evaluate_model.png)

*Figure 3. Evaluate Model results on the test set (5,298 houses).*

| Metric | Value |
|---|---|
| Mean Absolute Error | **75,057.80 $** |
| Root Mean Squared Error | 107,616.64 $ |
| Relative Squared Error | 0.166 |
| Relative Absolute Error | 0.376 |
| Coefficient of Determination (R²) | **0.834** |

**Interpretation:**
- **MAE = 75,058 $.** On average, the predicted price differs from the real sale price by about 75,000 $. That is about 15% of the average price in the test set (508,824 $). The example model in the task had an MAE of 167,365 $, so our error is **2.2 times smaller**.
- **R² = 0.834.** The model explains **83.4% of the variation in house prices** in the test set. The remaining 16.6% depends on things the dataset does not contain, such as the interior, the exact condition at the time of sale, or the negotiation between buyer and seller. In social and economic data, an R² above 0.8 is a strong result.
- **RMSE = 107,617 $ is clearly higher than MAE.** RMSE squares the errors before averaging, so large mistakes weigh more. The gap shows that most predictions are fairly close, but some houses are predicted with large errors.
- **Relative Squared Error = 0.166 (= 1 − R²).** The model's squared error is only 16.6% of the error of a naive model that always predicts the average price.
- **Relative Absolute Error = 0.376.** The model's absolute error is 37.6% of the absolute error of the same naive model.

### The Scored Labels column

Score Model adds one column to the test set: **Scored Labels**, the price predicted by the model for each house. Evaluate Model computes all the metrics above by comparing this column with the real `price`.

![Scored Labels](screenshots/scored_labels.webp)

*Figure 4. The Scored Labels column in the Score Model output.*

| Test set | `price` (real) | `Scored Labels` (predicted) |
|---|---|---|
| Mean | 508,824 | 510,294 |
| Median | 449,000 | 482,912 |
| SD | 264,151 | 240,899 |
| Min | 75,000 | **−128,799** |
| Max | 1,740,000 | 1,452,879 |

How the predictions behave:
1. **No systematic bias.** The mean prediction differs from the mean price by only about 1,500 $ (0.3%), so the model neither overestimates nor underestimates prices overall.
2. **Predictions are pulled towards the average.** They spread less than the real prices (SD 240,899 vs 264,151), the highest prediction is lower than the highest price (1.45 M vs 1.74 M), and the median prediction is higher than the real median. The model **underestimates expensive houses** (for example, a house sold for 775,000 $ was predicted at 571,424 $) and slightly overestimates cheap ones. The largest errors fall on expensive houses, which is why RMSE is much higher than MAE.
3. **Some predictions are negative** (minimum −128,799 $). A price cannot be negative. A linear model simply extends a straight line and has no lower limit, so for very small, cheap houses in cheap areas it can go below zero.
4. Like the real prices, the predictions are **right-skewed**, but with a shorter tail.

---

## 7. Conclusions

- A Linear Regression model in Azure ML Designer predicts King County house prices with an average error of **75,058 $** and explains **83.4%** of the variation in price on unseen data.
- The biggest improvements came from **data preparation**, not from the algorithm: treating `zipcode` as a category (location) and removing extreme outliers (1.9% of rows) together roughly halved the error compared with the task example.
- Keeping almost all features worked better than selecting the most correlated ones, because features that are weak on their own (age, location) add information when combined.

**Limitations:**
- The model **underestimates expensive houses** and can predict **negative prices** for very cheap ones. This is a consequence of the linear form of the model.
- Houses above 1.75 M $ or above 5,102 sqft were removed, so the model **should not be used for luxury houses**.
- The data covers 2014–2015 only, so the predicted prices reflect that market, not current prices.

**Possible improvements:**
- Predict **log(price)** instead of price: this reduces the skewness of the target, rules out negative predictions, and fits percentage-based price differences better.
- Try a non-linear algorithm such as **Boosted Decision Tree Regression** and compare it with Linear Regression in the same pipeline (second input of Evaluate Model).
- Add **Permutation Feature Importance** to see which features matter most for the model.
