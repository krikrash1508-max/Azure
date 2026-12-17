"""Builds the King County report as Word (REPORT.docx) and Markdown (REPORT.md)
from one source, so both always say the same.

Needs python-docx (not in the project .venv). Run from homework_kc/:
    <python with python-docx> build_report.py
Charts come from make_figures.py, Azure screenshots from screenshots/.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).parent

# ---------------------------------------------------------------- title page
TITLE = "House Sales in King County, USA: Predicting House Prices with Linear Regression"
TITLE_PAGE = [
    ("logo", "figures/kozminski_logo.png"),
    ("gap", 3),
    ("bold", "KOZMINSKI UNIVERSITY"),
    ("gap", 2),
    ("bold", "Introduction to Online Analysis and Data Mining"),
    ("bold", "Individual report: Class 10 homework (Linear Regression)"),
    ("gap", 2),
    ("bold", TITLE),
    ("gap", 1),
    ("plain", "[Name Surname], student ID [_____]"),
    ("plain", "Lecturer: Jacek Manko"),
    ("plain", "Date: 17-12-2026"),
    ("gap", 2),
    ("plain", "Academic Year 2026/2027"),
    ("plain", "Semester: winter"),
    ("gap", 1),
    ("plain", "I hereby certify that this paper is the result of my own work and that all sources I used have been reported."),
    ("gap", 2),
    ("sign", None),
    ("gap", 1),
    ("bold", "Kozminski University 2026"),
]

# ---------------------------------------------------------------- content
# Block types: h1, h2, p, bullets, numbered, table(header, rows, widths), img(path, width_cm, caption)
C = []
h1 = lambda t: C.append(("h1", t))
h2 = lambda t: C.append(("h2", t))
p = lambda t: C.append(("p", t))
bullets = lambda *t: C.append(("bullets", list(t)))
numbered = lambda *t: C.append(("numbered", list(t)))
table = lambda header, rows, widths=None: C.append(("table", header, rows, widths))
img = lambda path, width, caption: C.append(("img", path, width, caption))

p("This report documents a Machine Learning model built in Azure Machine Learning Designer to predict the sale price of houses in King County, USA. It follows the structure required by the task: objective, data exploration, data preparation, feature selection, the model and its evaluation. The work follows the CRISP-DM process: business understanding (section 1), data understanding (section 2), data preparation (sections 3–4), modelling (section 5) and evaluation (section 6).")
p("The report consists of seven sections:")
numbered(
    "Objective",
    "Data exploration",
    "Data preparation",
    "Feature selection",
    "Model",
    "Evaluation",
    "Conclusions",
)

# 1
h1("1. Objective")
p("The goal is to build a model in Azure ML Designer that predicts the sale price of a house in King County (Washington State, USA, including the city of Seattle) from its characteristics, such as living area, quality grade, location and age.")
p("Such a model has practical value for several groups. Sellers and buyers can check whether an asking price is reasonable, real estate agents can value a property quickly, and banks can estimate the value of a house used as collateral for a mortgage.")
p("The question the model answers is: **“How much will this house sell for?”** The answer is a number in US dollars, so this is a **supervised regression** task. It is supervised because every house in the training data has a known sale price (the label), and it is a regression because the target is a continuous number, not a category.")
bullets(
    "**Target:** `price`, the sale price in USD.",
    "**Features:** the other characteristics of the house (size, rooms, quality, view, location, year built, etc.).",
    "**Algorithm:** Linear Regression, as required by the task.",
)
p("Success is measured on test data that the model has not seen during training, with two metrics:")
bullets(
    "**Mean Absolute Error (MAE)** should be as **low** as possible. It is the average number of dollars by which a prediction misses the real price. The example model in the task description had MAE = 167,365 $, which is the benchmark to beat.",
    "**Coefficient of Determination (R²)** should be as **high** as possible (maximum 1.0). It shows what share of the variation in house prices the model explains.",
)
p("**Hypothesis.** The price of a house depends mainly on its size, its quality and its location. A model that uses the location (zipcode) together with the size and quality features, after removing extreme outliers, should be clearly better than the example model from the task.")

# 2
h1("2. Data exploration")
h2("2.1 Number of cases and features")
p("The dataset “House Sales in King County, USA” contains the sales of houses in King County between **2 May 2014 and 27 May 2015**. It contains **21,613 cases** (house sales) and **21 columns**: 1 target (`price`) and 20 features.")
p("There are no fully duplicated rows. 177 `id` values appear twice: the same house was sold twice during the period. These are two separate, valid sales, so they were kept.")
h2("2.2 Feature types")
p("In Azure the dataset was imported as a Tabular dataset with `id`, `date` and `zipcode` set to String. All other columns are numeric (integer or decimal). By meaning, the columns belong to the following types:")
table(
    ["Type", "Columns", "Comment"],
    [
        ["String (identifiers)", "id, date", "Describe the sale, not the house. Not used in the model."],
        ["Categorical (stored as numbers)", "zipcode (70 categories)", "Postal code of the area. Must be treated as a category: zipcode 98178 is not “more” than 98125."],
        ["Binary", "waterfront (0/1)", "Only 163 houses (0.75%) are on the waterfront."],
        ["Numeric, discrete / ordinal", "bedrooms, bathrooms, floors, view (0–4), condition (1–5), grade (1–13)", "Counts or ordered quality scales."],
        ["Numeric, continuous", "price (target), sqft_living, sqft_lot, sqft_above, sqft_basement, sqft_living15, sqft_lot15, lat, long, yr_built, yr_renovated", "Areas in square feet, coordinates, years."],
    ],
    [4, 5.5, 6.5],
)
p("Two columns are of the wrong type or need careful reading:")
bullets(
    "`zipcode` is stored as a number but is really a **category**. It was changed to categorical (Edit Metadata) and later turned into indicator (dummy) columns.",
    "In `yr_renovated` the value **0 means “never renovated”** (20,699 houses, 95.8%), not the year 0. The column therefore mixes two kinds of information.",
)
h2("2.3 Distribution of features")
p("Descriptive statistics of the raw data (SD = sample standard deviation; kurtosis = excess kurtosis, where 0 corresponds to a normal distribution):")
table(
    ["Feature", "Min", "Max", "Mean", "SD", "Median", "Skew.", "Kurt."],
    [
        ["price", "75,000", "7,700,000", "540,088", "367,127", "450,000", "4.02", "34.58"],
        ["bedrooms", "0", "33", "3.37", "0.93", "3", "1.97", "49.05"],
        ["bathrooms", "0", "8", "2.11", "0.77", "2.25", "0.51", "1.28"],
        ["sqft_living", "290", "13,540", "2,080", "918", "1,910", "1.47", "5.24"],
        ["sqft_lot", "520", "1,651,359", "15,107", "41,421", "7,618", "13.06", "285.01"],
        ["floors", "1", "3.5", "1.49", "0.54", "1.5", "0.62", "−0.48"],
        ["waterfront", "0", "1", "0.01", "0.09", "0", "11.38", "127.60"],
        ["view", "0", "4", "0.23", "0.77", "0", "3.40", "10.89"],
        ["condition", "1", "5", "3.41", "0.65", "3", "1.03", "0.53"],
        ["grade", "1", "13", "7.66", "1.18", "7", "0.77", "1.19"],
        ["sqft_above", "290", "9,410", "1,788", "828", "1,560", "1.45", "3.40"],
        ["sqft_basement", "0", "4,820", "292", "443", "0", "1.58", "2.71"],
        ["yr_built", "1900", "2015", "1971", "29.37", "1975", "−0.47", "−0.66"],
        ["yr_renovated", "0", "2015", "84", "402", "0", "4.55", "18.70"],
        ["lat", "47.16", "47.78", "47.56", "0.14", "47.57", "−0.49", "−0.68"],
        ["long", "−122.52", "−121.32", "−122.21", "0.14", "−122.23", "0.88", "1.05"],
        ["sqft_living15", "399", "6,210", "1,987", "685", "1,840", "1.11", "1.60"],
        ["sqft_lot15", "651", "871,200", "12,768", "27,304", "7,620", "9.51", "150.73"],
    ],
    [3.2, 1.8, 2.2, 1.8, 1.8, 1.8, 1.4, 1.4],
)
p("**Target `price`.** Price SKE = 4.02, which means a strong positive skewness (right-skewed distribution): most houses are relatively cheap, and a long tail of very expensive houses pulls the mean (540,088 $) well above the median (450,000 $). K = 34.58, which means the distribution is strongly leptokurtic: it has much heavier tails than a normal distribution, so extreme prices are frequent. The most expensive house (7.7 M $) costs 17 times the median.")
img("figures/fig_price_hist.png", 16, "Figure 1. Distribution of price before and after outlier removal (own visualisation).")
p("**Other features** (Figure 2):")
bullets(
    "**Size features are right-skewed.** `sqft_living` (SKE = 1.47) has most houses between 1,000 and 3,000 sqft and a thin tail up to 13,540 sqft. `sqft_lot` (SKE = 13.06, K = 285) and `sqft_lot15` (SKE = 9.51) are extremely skewed: a few rural plots are hundreds of times larger than a typical city plot, which is why Figure 2 shows `sqft_lot` on a logarithmic scale.",
    "**Rooms.** Most houses have 3 or 4 bedrooms and 1–2.5 bathrooms. The kurtosis of `bedrooms` (49.05) is driven by one single value of 33.",
    "**Quality.** `grade` is concentrated around 7–8 (median 7) on a 1–13 scale, and `condition` around 3 (median 3) on a 1–5 scale. Very low and very high values are rare.",
    "**Age.** `yr_built` is the only roughly symmetric feature (SKE = −0.47): houses were built fairly evenly between 1900 and 2015, with more construction after 1950 (median 1975).",
    "**Rare premium features.** `view` = 0 for 19,489 houses (90%), and only 163 houses have `waterfront` = 1. These features are rare, but they describe the most expensive houses.",
    "**Location.** `lat` and `long` are spread over the whole county. `zipcode` has 70 categories with between 50 and 602 sales each, so every area has enough data.",
)
img("figures/fig_features_hist.png", 16, "Figure 2. Distributions of the main features, raw data (own visualisation).")
h2("2.4 Relationships with the target")
p("Figure 3 shows the Pearson correlation of each numeric feature with `price`. The living area (`sqft_living`, r = .70) and the quality grade (`grade`, r = .67) are the strongest single predictors. `sqft_above` (r = .61) and `sqft_living15` (r = .59), the living area of the 15 nearest neighbours, are closely related to the living area itself. `yr_built` (r = .05), `condition` (r = .04) and `long` (r = .02) are almost unrelated to price on their own.")
img("figures/fig_correlation.png", 13, "Figure 3. Pearson correlation of numeric features with price (own visualisation).")
p("Two remarks are important. First, correlation does not mean causation: a large living area does not “cause” a high price on its own, it is a property that buyers value. Second, a weak correlation does not make a feature useless for a multiple regression, which looks at all features together. Section 4 shows this with the data.")
h2("2.5 Reliability of the dataset")
bullets(
    "**Missing values:** none in any column, so the reliability (1 − share of missing values) equals **1 for every feature**.",
    "**Data errors:** one house has **33 bedrooms** with only 1,620 sqft and 1.75 bathrooms. This is clearly a typing error (most likely 3) and was removed. 13 houses have 0 bedrooms and 10 have 0 bathrooms. These may be studios or unfinished buildings, so they were kept.",
    "**Redundant information:** `sqft_living = sqft_above + sqft_basement` holds in **100% of the rows**. The two parts carry no extra information.",
    "**Outliers:** extreme values are visible in `price` (max 7.7 M $ vs median 450,000 $), `sqft_living` (max 13,540 sqft), `sqft_lot` and `bedrooms` (Figures 1 and 2).",
    "**Data stability:** the data covers one year of sales (2014–2015) in one county, so stability is high within that period. House prices have changed a lot since then, however, so the model describes the 2014–2015 market, not today’s prices.",
)
p("Overall the dataset is **highly reliable**: it is complete, consistent, and only one clear error was found. The main issues for modelling are the skewed distributions with outliers, the wrongly typed `zipcode`, and the redundant area columns.")

# 3
h1("3. Data preparation")
p("All operations were done in Azure ML Designer. The table below lists the modules in the order of the pipeline (Figure 4) with the number of rows and columns after each step.")
table(
    ["#", "Module", "What was done", "Why", "Rows × cols"],
    [
        ["1", "Summarize Data", "Descriptive statistics of the raw data", "Data exploration (section 2)", "–"],
        ["2", "Apply Math Operation", "Subtract: yr_built − 2026, output mode Append", "Creates a house-age feature (see below)", "21,613 × 22"],
        ["3", "Select Columns in Dataset", "Exclude id, date, sqft_above, sqft_basement, yr_built", "Not house properties / duplicated information", "21,613 × 17"],
        ["4", "Edit Metadata", "zipcode → String, Make categorical", "Zipcode is an area label, not a quantity", "21,613 × 17"],
        ["5", "Clip Values #1", "price > 1,747,936 → Missing (ClipPeaks)", "Outliers in the target", "326 values"],
        ["6", "Clip Values #2", "sqft_living > 5,102 → Missing", "Outliers in the main size feature", "190 values"],
        ["7", "Clip Values #3", "bedrooms > 30 → Missing", "The data error (33 bedrooms)", "1 value"],
        ["8", "Clean Missing Data", "Remove entire row if price, sqft_living or bedrooms is missing", "Removes the rows marked in steps 5–7", "21,192 × 17"],
        ["9", "Convert to Indicator Values", "zipcode → 70 binary columns, overwrite", "Linear Regression needs numeric inputs", "21,192 × 86"],
        ["10", "Summarize Data", "Statistics after preparation", "Check the effect of the preparation", "–"],
    ],
    [0.7, 3.3, 4.6, 4.6, 2.5],
)
p("**House age (step 2).** Apply Math Operation computes `yr_built − 2026` and appends it as a new column. The result is negative (a house built in 1955 gets −71), so a higher value means a newer house. Age is easier to interpret than a calendar year. For a linear model, both carry the same information (they differ only by a constant), so the original `yr_built` was removed in step 3 to avoid a duplicate column.")
p("**Removed columns (step 3).** `id` and `date` identify the sale, not the house. `sqft_above` and `sqft_basement` add up exactly to `sqft_living`, so keeping all three would create perfect multicollinearity: the model could not separate their effects. `sqft_living` was kept because it has the strongest correlation with price.")
p("**Zipcode (steps 4 and 9).** Linear Regression multiplies every input by a weight. If zipcode stayed a number, the model would assume that the price changes steadily from 98001 to 98199, which has no meaning. Edit Metadata marks it as categorical, and Convert to Indicator Values (dummy coding) creates one 0/1 column per area, for example `zipcode-98004`. In this way the model learns a separate price adjustment for each of the 70 areas.")
p("**Outliers (steps 5–8).** Outliers were detected with the **Z-score method** with a threshold of **±3.29 SD** (p < .001). Clip Values needs the threshold in the original units, so it was converted back from the Z-score:")
bullets(
    "`price`: M + 3.29 · SD = 540,088 + 3.29 × 367,127 = **1,747,936 $**",
    "`sqft_living`: M + 3.29 · SD = 2,080 + 3.29 × 918 = **5,102 sqft**",
)
p("No lower threshold was needed, because M − 3.29 · SD is below zero for both features. Clip Values replaced the extreme values with *Missing*, and Clean Missing Data then removed the whole rows. The outlier handling was **hypothesis-driven**: it was applied to the target and to its strongest predictor, because extreme values there pull the regression line the most. Other skewed features (for example `sqft_lot`) were not cut, because they are only weakly related to price and cutting them would remove many more rows.")
p("In total **421 rows (1.9%)** were removed: 326 because of `price`, 190 because of `sqft_living` (many of them are the same houses), and 1 because of `bedrooms`. This is well within the usual limit of 5–10% of rows. The effect on the target:")
table(
    ["price", "Before", "After"],
    [
        ["Rows", "21,613", "21,192"],
        ["Max", "7,700,000", "1,740,000"],
        ["Mean", "540,088", "508,003"],
        ["SD", "367,127", "264,057"],
        ["Skewness", "4.02", "1.49"],
        ["Kurtosis", "34.58", "2.92"],
    ],
    [4, 4, 4],
)
p("The distribution of `price` is still right-skewed, but much less (Figure 1, right), and the extreme tail is gone. `sqft_living` changed in the same way (skewness 1.47 → 0.77).")
p("**Steps that were deliberately not used:**")
bullets(
    "**Missing value imputation:** not needed, the raw data has no missing values.",
    "**Normalize Data:** for Linear Regression (ordinary least squares), rescaling a feature does not change the predictions, MAE or R², only the size of its weight. Normalizing the target `price` would express MAE in standard deviations instead of dollars and make it impossible to compare with the task example. The outliers were already handled with Clip Values.",
    "**Group Data into Bins:** binning replaces exact values with ranges and loses information. A house of 1,100 sqft and one of 1,900 sqft would fall into the same bin, although their prices differ by about 90,000 $.",
)

# 4
h1("4. Feature selection")
p("**Method: knowledge-based selection, checked empirically.** Columns were removed only if they do not describe the house or if they duplicate another column. All other features were kept. Filter Based Feature Selection with Pearson correlation was tested as an alternative and rejected.")
p("Removed (5 columns):")
bullets(
    "`id`, `date`: identifiers of the sale, not characteristics of the house.",
    "`sqft_above`, `sqft_basement`: their sum equals `sqft_living` in every row.",
    "`yr_built`: replaced by the house-age column from Apply Math Operation.",
)
p("**Why not filter-based selection by Pearson correlation.** Several feature sets were compared with the same 75/25 split, averaged over 5 random splits (own check in Python):")
table(
    ["Features used", "MAE ($)", "R²"],
    [
        ["Top-5 by correlation", "161,080", ".545"],
        ["Top-8 by correlation", "154,534", ".583"],
        ["All 17 numeric features", "126,297", ".693"],
        ["15 numeric, outliers removed", "101,389", ".708"],
        ["15 numeric + zipcode as category, outliers removed", "≈ 75,000", "≈ .83"],
    ],
    [9, 3, 2],
)
p("Selecting the most correlated features made the model **worse**, not better. Pearson correlation looks at each feature on its own, while a multiple regression uses all of them together. For example, `yr_built` alone is almost unrelated to price (r = .05), but for two houses of the same size and grade the age does make a difference. The biggest gain came from `zipcode` (MAE down by about 25,000 $), because location is one of the main drivers of house prices. Its numeric correlation is meaningless, so a Pearson filter would have dropped it. Removing the outliers lowered MAE by about another 25,000 $.")
p("**Final feature set: 16 features, 85 model inputs.**")
bullets(
    "15 numeric: `bedrooms`, `bathrooms`, `sqft_living`, `sqft_lot`, `floors`, `waterfront`, `view`, `condition`, `grade`, `yr_renovated`, `lat`, `long`, `sqft_living15`, `sqft_lot15`, house age (`yr_built − 2026`).",
    "1 categorical: `zipcode`, expanded to 70 indicator columns.",
)
p("The final dataset has **21,192 rows × 86 columns** (85 inputs + `price`). With more than 15,000 training rows for 85 inputs, there is enough data to estimate every weight.")

# 5
h1("5. Model")
h2("5.1 Choice of algorithm")
p("The task requires Linear Regression. It is also a reasonable choice when the criteria for selecting an algorithm are checked:")
bullets(
    "**Accuracy:** an approximate price is acceptable for a first valuation, and simple models are less likely to overfit.",
    "**Training time:** Linear Regression trains in seconds even on 16,000 rows and 85 inputs.",
    "**Linearity:** the main relationships are close to linear (a larger house or a higher grade means a higher price). The weak point is the most expensive houses (see section 6.3).",
    "**Number of parameters:** the default settings need no tuning.",
    "**Number of features:** 85 inputs are few compared with the number of rows.",
)
h2("5.2 How Linear Regression works")
p("Multiple linear regression predicts the target as a weighted sum of the features:")
p("price = b0 + b1·x1 + b2·x2 + … + bn·xn + ε")
p("Here b0 is the intercept (bias), b1…bn are the weights of the features, and ε is the error (residual), the difference between the real and the predicted price. Each weight shows how much the predicted price changes when that feature grows by 1 and all other features stay the same. The **Ordinary Least Squares** method chooses the weights so that the sum of squared residuals over the training data is as small as possible.")
h2("5.3 Pipeline")
img("screenshots/pipeline.png", 11.5, "Figure 4. The whole pipeline in Azure ML Designer; all modules completed successfully.")
p("The modelling part of the pipeline:")
bullets(
    "**Split Data** divides the 21,192 prepared rows into a training set and a test set.",
    "**Linear Regression** with default settings: solution method Ordinary Least Squares, intercept included.",
    "**Train Model** fits the weights on the training set, with `price` as the label column.",
    "**Score Model** applies the trained model to the test set and adds the predicted price (Scored Labels).",
    "**Evaluate Model** compares the predicted and real prices and computes the error metrics.",
)
h2("5.4 Split Data")
img("screenshots/split_data_properties.png", 10, "Figure 5. Split Data properties.")
bullets(
    "**Split Rows, 0.75:** 75% of the rows (**15,894**) are used for training and 25% (**5,298**) for testing.",
    "**Why a test set:** the model is evaluated on houses it never saw during training. This shows how well it works on new data and protects against overfitting, where a model memorises the training data and fails on new cases.",
    "**Randomized split = True:** rows are assigned at random, so the training and test sets are similar (for example, not all early sales in training and late sales in testing).",
    "**Random seed = 123:** fixes the random split, so every run uses the same rows and gives the same metrics (reproducibility). The value itself does not matter.",
    "**Stratified split = False:** stratification keeps the share of each class equal in both sets. It is meant for categorical targets, and `price` is numeric.",
)

# 6
h1("6. Evaluation")
h2("6.1 Results")
img("screenshots/evaluate_model.png", 15, "Figure 6. Evaluate Model results on the test set (5,298 houses).")
table(
    ["Metric", "Value", "Meaning"],
    [
        ["Mean Absolute Error (MAE)", "75,057.80 $", "Average absolute difference between predicted and real price"],
        ["Root Mean Squared Error (RMSE)", "107,616.64 $", "Square root of the average squared error; large errors weigh more"],
        ["Relative Squared Error (RSE)", "0.166", "Squared error relative to a model that always predicts the mean price"],
        ["Relative Absolute Error (RAE)", "0.376", "Absolute error relative to the same naive model"],
        ["Coefficient of Determination (R²)", "0.834", "Share of the variation in price explained by the model"],
    ],
    [5, 3, 8],
)
h2("6.2 Interpretation")
bullets(
    "**MAE = 75,058 $.** On average the predicted price differs from the real sale price by about 75,000 $, which is about 15% of the average price in the test set (508,824 $). The example model in the task had MAE = 167,365 $, so our error is **2.2 times smaller**.",
    "**R² = 0.834.** Knowing the features, the model explains **83.4% of the variance in house prices** in the test set. The remaining 16.6% depends on things the dataset does not describe, such as the interior, the exact state of the house at the time of sale, or the negotiation between buyer and seller. An R² above 0.8 is a strong result for economic data.",
    "**RMSE = 107,617 $ is clearly higher than MAE.** RMSE squares the errors before averaging, so a few large errors increase it more than MAE. The gap shows that most predictions are fairly close, but some houses are predicted with large errors (section 6.3).",
    "**RSE = 0.166 (= 1 − R²).** The model’s squared error is only 16.6% of the error of a naive model that predicts the average price for every house.",
    "**RAE = 0.376.** The model’s absolute error is 37.6% of the absolute error of the same naive model.",
)
p("The hypothesis from section 1 is confirmed: with location, size and quality features, and with extreme outliers removed, the model clearly beats the task example. As an extra check, the same preparation and model were repeated in Python with a different random split. The result was MAE = 77,365 $ and R² = 0.824, very close to Azure, so the result does not depend on one lucky split.")
h2("6.3 The Scored Labels column: what it does and how it behaves")
p("Score Model adds one new column to the test set: **Scored Labels**, the price predicted by the model for each house. Evaluate Model computes all the metrics above from the difference between this column and the real `price` (the residual = price − Scored Labels).")
img("screenshots/scored_labels.png", 15, "Figure 7. The Scored Labels column in the Score Model output.")
img("screenshots/test_set_price.png", 15, "Figure 8. The real price in the same test set, for comparison.")
table(
    ["Test set (5,298 houses)", "price (real)", "Scored Labels (predicted)"],
    [
        ["Mean", "508,824", "510,294"],
        ["Median", "449,000", "482,912"],
        ["SD", "264,151", "240,899"],
        ["Min", "75,000", "−128,799"],
        ["Max", "1,740,000", "1,452,879"],
    ],
    [5.5, 4, 5],
)
p("How the predictions behave:")
numbered(
    "**No overall bias.** The mean prediction differs from the mean real price by only about 1,500 $ (0.3%). Across the whole test set, the model neither overestimates nor underestimates prices.",
    "**Predictions are pulled towards the average.** They spread less than the real prices (SD 240,899 vs 264,151), and the highest prediction is lower than the highest price (1.45 M vs 1.74 M $). Figure 9 shows this: up to about 1 M $ the points lie around the line of perfect prediction, but above it most points lie below the line.",
    "**Expensive houses are underestimated.** The table below Figure 9 shows that the average error grows with the price, from about 57,000 $ for houses under 300,000 $ to about 253,000 $ for houses over 1 M $, and that expensive houses are predicted on average 241,000 $ too low. For example, a house sold for 775,000 $ was predicted at 571,424 $. These large errors explain why RMSE is much higher than MAE.",
    "**A few predictions are negative** (minimum −128,799 $). A price cannot be negative. Linear Regression simply extends a straight line and has no lower limit, so for a very small, cheap house in a cheap area the sum of weights can fall below zero. Only a handful of the 5,298 houses are affected.",
    "Like the real prices, the predictions are **right-skewed**, but with a shorter tail.",
)
img("figures/fig_pred_vs_real.png", 10, "Figure 9. Predicted vs real price on a test set (own visualisation: the same preparation and model repeated in Python).")
table(
    ["Real price", "Average absolute error", "Average residual (real − predicted)"],
    [
        ["up to 300,000 $", "56,603 $", "≈ 0 $"],
        ["300,000–500,000 $", "65,212 $", "−28,477 $ (slightly overestimated)"],
        ["500,000–750,000 $", "72,075 $", "−10,721 $"],
        ["750,000–1,000,000 $", "88,562 $", "+32,496 $ (underestimated)"],
        ["over 1,000,000 $", "253,372 $", "+241,012 $ (strongly underestimated)"],
    ],
    [4.5, 4.5, 7],
)
p("*Errors by price range (Python replica of the model).*")
h2("6.4 Which features drive the price")
p("The weights of the model show how each feature affects the predicted price when all other features stay the same. The weights below come from the Python replica of the model (the Azure model gives very similar values):")
table(
    ["Feature", "Weight", "Meaning (all other features equal)"],
    [
        ["waterfront", "+276,331 $", "a house on the waterfront costs about 276,000 $ more"],
        ["grade", "+60,281 $", "each step up on the 1–13 quality scale adds about 60,000 $"],
        ["view", "+41,179 $", "each step up on the 0–4 view scale adds about 41,000 $"],
        ["condition", "+24,512 $", "each step up on the 1–5 condition scale adds about 25,000 $"],
        ["sqft_living", "+115 $", "each extra square foot of living area adds about 115 $"],
        ["bedrooms", "−8,388 $", "an extra bedroom in the same area means smaller rooms, so a slightly lower price"],
        ["house age (yr_built − 2026)", "−624 $", "a house newer by one year is about 600 $ cheaper; older houses are often in established, more central neighbourhoods"],
        ["zipcode", "up to +801,714 $", "the most expensive area (98039, Medina) compared with the reference area 98001"],
    ],
    [4.2, 3, 8.8],
)
p("Location (zipcode, waterfront, view, latitude), quality (grade, condition) and size are the main drivers of the price. This matches the hypothesis and explains why adding zipcode improved the model so much.")

# 7
h1("7. Conclusions")
p("A Linear Regression model in Azure ML Designer predicts the sale price of houses in King County with an average error of **75,058 $** and explains **83.4%** of the variation in price on data it has not seen. Compared with the example model in the task (MAE = 167,365 $), the error is 2.2 times smaller.")
p("**Main findings:**")
bullets(
    "Data preparation mattered more than the algorithm. Treating `zipcode` as a category and removing 1.9% of extreme outliers each lowered the error by about 25,000 $.",
    "Keeping nearly all features worked better than selecting only the most correlated ones. Features that are weak on their own, such as age and location, add information in combination with the others.",
    "Location, quality and living area are the main drivers of house prices in King County.",
)
p("**Limitations:**")
bullets(
    "The model **underestimates expensive houses** and can predict **negative prices** for a few very cheap ones. This follows from the straight-line form of the model.",
    "Houses above 1.75 M $ or above 5,102 sqft were removed, so the model **should not be used for luxury houses**.",
    "The data covers only 2014–2015 and only King County. The predicted prices reflect that market, not current prices or other regions.",
    "The model does not know about the interior, renovations in detail, or market timing, which is part of the unexplained 16.6%.",
)
p("**Possible improvements:**")
bullets(
    "Predict **log(price)** instead of the price. This reduces the skewness of the target, rules out negative predictions, and fits the fact that prices differ in percentages rather than in fixed amounts.",
    "Try a non-linear algorithm such as **Boosted Decision Tree Regression** and compare it with Linear Regression in the same pipeline (second input of Evaluate Model).",
    "Use **Permutation Feature Importance** in Azure to measure which features matter most.",
    "Add features such as the month of sale or the time since the last renovation.",
)
p("**Practical use.** The model can serve as a quick first valuation tool for typical houses in King County, for example on a real estate website or for a bank checking a mortgage application. For expensive houses a human appraiser is still needed.")


# ---------------------------------------------------------------- renderers
FONT = "Times New Roman"


def add_runs(par, text, size=None, italic=False):
    """Supports **bold** and `code` (rendered as plain text) inside a paragraph."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        bold = part.startswith("**")
        ital = italic or (part.startswith("*") and not bold)
        t = part.strip("*").replace("`", "")
        r = par.add_run(t)
        r.bold = bold
        r.italic = ital
        if size:
            r.font.size = Pt(size)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def page_number_footer(section):
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = par.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        run._r.append(el)


def build_docx(path):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15
    for name, size, before in (("Heading 1", 16, 18), ("Heading 2", 13, 12)):
        h = doc.styles[name]
        h.font.name = FONT
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
        h.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
        h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        h.element.rPr.rFonts.set(qn("w:ascii"), FONT)
        h.paragraph_format.space_before = Pt(before)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.5))
    sec.different_first_page_header_footer = True
    page_number_footer(sec)

    # title page
    for kind, val in TITLE_PAGE:
        if kind == "logo":
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.add_run().add_picture(str(HERE / val), width=Cm(7))
        elif kind == "gap":
            for _ in range(val):
                doc.add_paragraph()
        elif kind == "sign":
            par = doc.add_paragraph("-" * 50)
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            par = doc.add_paragraph("Signature")
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        else:
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = par.add_run(val)
            r.bold = kind == "bold"
    doc.add_page_break()

    for block in C:
        kind = block[0]
        if kind == "h1":
            doc.add_heading(block[1], level=1)
        elif kind == "h2":
            doc.add_heading(block[1], level=2)
        elif kind == "p":
            par = doc.add_paragraph()
            add_runs(par, block[1])
            if block[1].startswith("price = b0"):
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind in ("bullets", "numbered"):
            style = "List Bullet" if kind == "bullets" else "List Number"
            for item in block[1]:
                par = doc.add_paragraph(style=style)
                add_runs(par, item)
                par.paragraph_format.space_after = Pt(3)
        elif kind == "table":
            _, header, rows, widths = block
            t = doc.add_table(rows=1, cols=len(header))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, htxt in enumerate(header):
                cell = t.rows[0].cells[i]
                cell.text = ""
                add_runs(cell.paragraphs[0], htxt, size=10)
                cell.paragraphs[0].runs[0].bold = True
                shade(cell, "D9E2F3")
            for row in rows:
                cells = t.add_row().cells
                for i, v in enumerate(row):
                    cells[i].text = ""
                    add_runs(cells[i].paragraphs[0], v, size=10)
            if widths:
                for row in t.rows:
                    for i, w in enumerate(widths):
                        row.cells[i].width = Cm(w)
            for row in t.rows:
                for cell in row.cells:
                    for par in cell.paragraphs:
                        par.paragraph_format.space_after = Pt(0)
                        par.paragraph_format.line_spacing = 1.0
            doc.add_paragraph()
        elif kind == "img":
            _, pth, width, caption = block
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.keep_with_next = True
            par.add_run().add_picture(str(HERE / pth), width=Cm(width))
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(cap, caption, size=10, italic=True)
    doc.save(path)


def build_md(path):
    out = [f"# {TITLE}", "", "*Kozminski University · Introduction to Online Analysis and Data Mining · Class 10 homework (Linear Regression) · Word version with title page: REPORT.docx*", ""]
    for block in C:
        kind = block[0]
        if kind == "h1":
            out += ["---", "", f"## {block[1]}", ""]
        elif kind == "h2":
            out += [f"### {block[1]}", ""]
        elif kind == "p":
            out += [block[1], ""]
        elif kind == "bullets":
            out += [f"- {x}" for x in block[1]] + [""]
        elif kind == "numbered":
            out += [f"{i}. {x}" for i, x in enumerate(block[1], 1)] + [""]
        elif kind == "table":
            _, header, rows, _w = block
            out += ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
            out += ["| " + " | ".join(r) + " |" for r in rows] + [""]
        elif kind == "img":
            _, pth, _w, caption = block
            out += [f"![{caption}]({pth})", "", f"*{caption}*", ""]
    Path(path).write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    build_docx(HERE / "REPORT.docx")
    build_md(HERE / "REPORT.md")
    print("ok")
