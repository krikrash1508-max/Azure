"""Short version of the King County report (about 10 pages), in simple English,
without the Python charts. Builds REPORT_SHORT.docx and REPORT_SHORT.md.

Reuses the title page and renderers from build_report.py; only the content differs.
Needs python-docx. Run from homework_kc/:
    <python with python-docx> build_report_short.py
"""
import build_report as br

HERE = br.HERE

# ---------------------------------------------------------------- title page
br.TITLE_PAGE[:] = [
    ("plain", "Name Surname") if v == "[Name Surname], student ID [_____]" else (k, v)
    for k, v in br.TITLE_PAGE
]

# ---------------------------------------------------------------- content
br.C.clear()
h1, h2, p, bullets, numbered, table, img = br.h1, br.h2, br.p, br.bullets, br.numbered, br.table, br.img

p("In this report I build a model in Azure Machine Learning Designer that predicts the sale price of a house in King County, USA. The report has seven parts:")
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
p("King County is in Washington State, USA, and includes the city of Seattle. The goal is to predict **how much a house will sell for**, using its characteristics: size, number of rooms, quality, view, location and age.")
p("This is useful for many people. A seller or a buyer can check if a price is fair. A real estate agent can value a house quickly. A bank can check the value of a house before it gives a mortgage.")
p("The answer of the model is a number in dollars. That is why this is a **regression** task. It is also **supervised** learning, because for every house in the data we already know the real price.")
bullets(
    "**Target (label):** `price`, the sale price in USD.",
    "**Features:** all other information about the house.",
    "**Algorithm:** Linear Regression (required by the task).",
)
p("I measure success on test data, which the model did not see during training:")
bullets(
    "**MAE (Mean Absolute Error)** should be **low**. It is the average error in dollars. The example model in the task had MAE = 167,365 $. My goal is to beat it.",
    "**R² (Coefficient of Determination)** should be **high** (the best is 1.0). It shows how much of the difference between house prices the model can explain.",
)
p("**Hypothesis.** The price depends mostly on the size, the quality and the location of the house. If I use the location (zipcode) and remove extreme values, the model should be much better than the example model.")

# 2
h1("2. Data exploration")
h2("2.1 Cases and features")
p("The dataset has **21,613 house sales** from **May 2014 to May 2015** and **21 columns**: 1 target (`price`) and 20 features. There are no duplicate rows. 177 houses were sold twice in this year. These are two real sales, so I kept both.")
h2("2.2 Feature types")
table(
    ["Type", "Columns", "Comment"],
    [
        ["Text (identifiers)", "id, date", "Describe the sale, not the house. Not used."],
        ["Category", "zipcode (70 areas)", "Stored as a number, but it is a name of an area."],
        ["Binary (0/1)", "waterfront", "Only 163 houses (0.75%) are by the water."],
        ["Numeric, scale or count", "bedrooms, bathrooms, floors, view (0–4), condition (1–5), grade (1–13)", "Small whole numbers or quality scores."],
        ["Numeric, continuous", "price, sqft_living, sqft_lot, sqft_above, sqft_basement, sqft_living15, sqft_lot15, lat, long, yr_built, yr_renovated", "Areas in square feet, coordinates, years."],
    ],
    [3.6, 6.2, 6.2],
)
p("Two columns need attention. `zipcode` looks like a number, but it is a **category**: area 98178 is not “more” than area 98125. In `yr_renovated`, the value **0 means “never renovated”** (95.8% of houses), not the year 0.")
h2("2.3 Distribution of the features")
p("The table shows the main statistics of the raw data, from Summarize Data in Azure. SD is the standard deviation. Skewness shows if the data has a long tail on one side (0 = symmetric). Kurtosis shows how many extreme values there are (0 = like a normal distribution).")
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
        ["yr_built", "1900", "2015", "1971", "29.37", "1975", "−0.47", "−0.66"],
        ["sqft_living15", "399", "6,210", "1,987", "685", "1,840", "1.11", "1.60"],
    ],
    [3.2, 1.8, 2.2, 1.8, 1.8, 1.8, 1.4, 1.4],
)
p("**Price.** Skewness is 4.02, so the distribution has a long tail to the right. Most houses are not very expensive, but a few are extremely expensive. Because of them, the mean (540,088 $) is much higher than the median (450,000 $). Kurtosis is 34.58, which means many more extreme prices than in a normal distribution. The most expensive house (7.7 M $) costs 17 times more than the median house.")
p("**Other features:**")
bullets(
    "**Size** is also skewed to the right. Most houses have 1,000–3,000 sqft of living area. The lot size (`sqft_lot`) is extremely skewed: a few rural plots are hundreds of times bigger than a city plot.",
    "**Rooms.** Most houses have 3–4 bedrooms and 1–2.5 bathrooms.",
    "**Quality.** Most houses have `grade` 7–8 (scale 1–13) and `condition` 3 (scale 1–5).",
    "**Age.** `yr_built` is almost symmetric. Houses were built from 1900 to 2015, the median is 1975.",
    "**Rare features.** 90% of houses have `view` = 0, and less than 1% are by the water. These features are rare, but they belong to the most expensive houses.",
)
h2("2.4 Relation with the price")
p("The strongest single features are the living area (`sqft_living`, correlation r = .70) and the quality grade (`grade`, r = .67). The year of building (r = .05) and the condition (r = .04) are almost not related to the price on their own. But a weak correlation does not mean that a feature is useless. Linear Regression uses all features together, and section 4 shows that these features still help.")
h2("2.5 Reliability of the data")
bullets(
    "**Missing values:** none. The data is complete, so the reliability of every feature is 1.",
    "**Errors:** one house has **33 bedrooms** but only 1,620 sqft. This is clearly a typing error (probably 3), so I removed it.",
    "**Duplicated information:** `sqft_living` = `sqft_above` + `sqft_basement` in every row.",
    "**Outliers:** very extreme values in `price`, `sqft_living`, `sqft_lot` and `bedrooms`.",
    "**Time:** the data is from 2014–2015 only. Prices today are different, so the model describes that market.",
)
p("In general the data is **very reliable**. The main problems are the outliers, the wrong type of `zipcode` and the duplicated area columns.")

# 3
h1("3. Data preparation")
p("I did all steps in Azure ML Designer. The table shows the modules in the order of the pipeline.")
table(
    ["#", "Module", "What I did", "Why", "Rows × cols"],
    [
        ["1", "Summarize Data", "Statistics of the raw data", "Data exploration", "–"],
        ["2", "Apply Math Operation", "yr_built − 2026, Append", "New feature: house age", "21,613 × 22"],
        ["3", "Select Columns in Dataset", "Exclude id, date, sqft_above, sqft_basement, yr_built", "Not about the house, or duplicated", "21,613 × 17"],
        ["4", "Edit Metadata", "zipcode → String, categorical", "Zipcode is an area, not a quantity", "21,613 × 17"],
        ["5", "Clip Values #1", "price > 1,747,936 → Missing", "Outliers in the target", "326 values"],
        ["6", "Clip Values #2", "sqft_living > 5,102 → Missing", "Outliers in living area", "190 values"],
        ["7", "Clip Values #3", "bedrooms > 30 → Missing", "The 33-bedroom error", "1 value"],
        ["8", "Clean Missing Data", "Remove entire row", "Removes rows from steps 5–7", "21,192 × 17"],
        ["9", "Convert to Indicator Values", "zipcode → 70 columns of 0/1", "The model needs numbers", "21,192 × 86"],
        ["10", "Summarize Data", "Statistics after preparation", "Check the result", "–"],
    ],
    [0.7, 3.3, 4.6, 4.6, 2.5],
)
p("**House age (step 2).** Apply Math Operation calculates `yr_built − 2026` and adds it as a new column. For example, a house built in 1955 gets −71. A higher value means a newer house. The old `yr_built` column was removed in step 3, because it has the same information.")
p("**Removed columns (step 3).** `id` and `date` describe the sale, not the house. `sqft_above` and `sqft_basement` together are exactly `sqft_living`. If I kept all three, the model could not separate their effects (multicollinearity).")
p("**Zipcode (steps 4 and 9).** Linear Regression multiplies each input by a weight. If zipcode stayed a number, the model would think that price goes up or down from 98001 to 98199, which makes no sense. So I marked it as a category and turned it into 70 columns with 0 or 1 (dummy variables). Now the model learns a separate price effect for every area.")
p("**Outliers (steps 5–8).** I used the **Z-score method** with the limit **±3.29 SD**. Clip Values needs the limit in normal units, so I calculated it:")
bullets(
    "`price`: 540,088 + 3.29 × 367,127 = **1,747,936 $**",
    "`sqft_living`: 2,080 + 3.29 × 918 = **5,102 sqft**",
)
p("A lower limit was not needed, because mean − 3.29 × SD is below zero. Clip Values changed the extreme values to *Missing*, and Clean Missing Data removed these rows. I cleaned only the target and its strongest feature, because outliers there have the biggest effect on the regression line.")
p("In total I removed **421 rows (1.9%)**. This is less than the usual limit of 5%. The effect on the price:")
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
p("The price is still a bit skewed, but much less, and the extreme tail is gone.")
p("**Steps I did not use:**")
bullets(
    "**Clean missing values (replace):** not needed, the data had no missing values.",
    "**Normalize Data:** for Linear Regression it does not change the predictions or R². It would also change MAE from dollars to other units, so I could not compare it with the example.",
    "**Group Data into Bins:** bins lose information. A house of 1,100 sqft and a house of 1,900 sqft would be in the same bin, but their prices are very different.",
)

# 4
h1("4. Feature selection")
p("**Method: selection based on knowledge.** I removed only columns that do not describe the house or that repeat another column. I kept all other features.")
bullets(
    "`id`, `date`: they describe the sale, not the house.",
    "`sqft_above`, `sqft_basement`: together they equal `sqft_living`.",
    "`yr_built`: replaced by the house age column.",
)
p("**Why I did not choose only the most correlated features.** I compared several sets of features with the same 75/25 split (my own check in Python, average of 5 splits):")
table(
    ["Features used", "MAE ($)", "R²"],
    [
        ["Top-5 by correlation", "161,080", ".545"],
        ["Top-8 by correlation", "154,534", ".583"],
        ["All 17 numeric features", "126,297", ".693"],
        ["15 numeric, outliers removed", "101,389", ".708"],
        ["15 numeric + zipcode, outliers removed", "≈ 75,000", "≈ .83"],
    ],
    [9, 3, 2],
)
p("Using only the top features made the model **worse**. Correlation looks at one feature at a time, but the model uses all of them together. The biggest improvement came from `zipcode` (MAE about 25,000 $ lower), because location is very important for price. A correlation filter would remove zipcode, because as a number it has no meaning. Removing outliers lowered MAE by about another 25,000 $.")
p("**Final set: 16 features = 85 model inputs.** 15 numeric features (`bedrooms`, `bathrooms`, `sqft_living`, `sqft_lot`, `floors`, `waterfront`, `view`, `condition`, `grade`, `yr_renovated`, `lat`, `long`, `sqft_living15`, `sqft_lot15`, house age) and `zipcode` as 70 columns of 0/1. The final data has **21,192 rows × 86 columns**.")

# 5
h1("5. Model")
h2("5.1 Why Linear Regression")
bullets(
    "**Accuracy:** an approximate price is enough for a first valuation.",
    "**Speed:** it trains in a few seconds.",
    "**Linearity:** the main relations are close to a straight line: a bigger house or a better grade means a higher price.",
    "**Simple settings:** the default parameters work well.",
    "**Enough data:** about 16,000 training rows for 85 inputs.",
)
h2("5.2 How it works")
p("Linear Regression calculates the price as a weighted sum of the features:")
p("price = b0 + b1·x1 + b2·x2 + … + bn·xn + ε")
p("b0 is the starting value (intercept), b1…bn are the weights, and ε is the error. A weight shows how much the price changes when one feature grows by 1 and all others stay the same. The **Ordinary Least Squares** method finds the weights that make the squared errors on the training data as small as possible.")
h2("5.3 Pipeline")
img("screenshots/pipeline.png", 9.5, "Figure 1. The full pipeline in Azure ML Designer. All modules finished successfully.")
bullets(
    "**Split Data** divides the data into a training set and a test set.",
    "**Linear Regression** with default settings (Ordinary Least Squares, with intercept).",
    "**Train Model** learns the weights from the training set. The label column is `price`.",
    "**Score Model** uses the model on the test set and adds the predicted price (Scored Labels).",
    "**Evaluate Model** compares the predicted and real prices and calculates the errors.",
)
h2("5.4 Split Data settings")
img("screenshots/split_data_properties.png", 10, "Figure 2. Split Data settings.")
bullets(
    "**Fraction 0.75:** 75% of rows (**15,894**) for training, 25% (**5,298**) for testing. The model is tested on houses it has never seen, so we know how it works on new data and we can see overfitting.",
    "**Randomized split = True:** rows go to the two sets at random, so both sets are similar.",
    "**Random seed = 123:** every run uses the same split, so the results can be repeated.",
    "**Stratified split = False:** stratification is for categories, and price is a number.",
)

# 6
h1("6. Evaluation")
h2("6.1 Results")
img("screenshots/evaluate_model.png", 14, "Figure 3. Evaluate Model results on the test set (5,298 houses).")
table(
    ["Metric", "Value", "Meaning"],
    [
        ["MAE", "75,057.80 $", "Average error in dollars"],
        ["RMSE", "107,616.64 $", "Like MAE, but big errors count more"],
        ["RSE", "0.166", "Squared error compared with always guessing the mean price"],
        ["RAE", "0.376", "Absolute error compared with always guessing the mean price"],
        ["R²", "0.834", "Share of price differences the model explains"],
    ],
    [2.5, 3.5, 10],
)
h2("6.2 What the numbers mean")
bullets(
    "**MAE = 75,058 $.** On average, the predicted price is about 75,000 $ away from the real price. This is about 15% of the average price. The example model had MAE = 167,365 $, so my error is **2.2 times smaller**.",
    "**R² = 0.834.** The model explains **83.4%** of the differences in house prices. The other 16.6% depends on things that are not in the data, for example the interior or the negotiation between buyer and seller. R² above 0.8 is a strong result.",
    "**RMSE is much higher than MAE.** RMSE punishes big errors more. So most predictions are quite close, but a few houses have big errors.",
    "**RSE = 0.166 and RAE = 0.376.** The model's error is much smaller than the error of a simple guess (the mean price for every house).",
)
p("**The hypothesis is confirmed.** With location, size and quality, and without extreme outliers, the model is much better than the example. I also repeated the model in Python with a different split and got MAE = 77,365 $ and R² = 0.824, almost the same. So the result is not just luck.")
h2("6.3 The Scored Labels column")
p("Score Model adds a new column, **Scored Labels**. It is the price that the model predicts for each house in the test set. Evaluate Model calculates all metrics from the difference between this column and the real `price`.")
img("screenshots/scored_labels.png", 13, "Figure 4. The Scored Labels column (predicted price) in Score Model.")
table(
    ["Test set (5,298 houses)", "price (real)", "Scored Labels (predicted)"],
    [
        ["Mean", "508,824", "510,294"],
        ["Median", "449,000", "482,912"],
        ["SD", "264,151", "240,899"],
        ["Min", "75,000", "−128,799"],
        ["Max", "1,740,000", "1,452,879"],
    ],
    [5.5, 4.5, 5.5],
)
p("What I see in this column:")
numbered(
    "**No general bias.** The average prediction is only about 1,500 $ (0.3%) different from the average real price.",
    "**Predictions are closer to the average.** They spread less than real prices (SD 240,899 vs 264,151), and the highest prediction (1.45 M $) is lower than the highest price (1.74 M $).",
    "**Expensive houses are predicted too low.** For houses over 1 M $ the average error is about 250,000 $. For cheap houses it is about 57,000 $. These big errors are why RMSE is higher than MAE.",
    "**A few predictions are negative** (the lowest is −128,799 $). A price cannot be negative, but a straight line has no lower limit. This happens only for a few very small, cheap houses.",
)
h2("6.4 What drives the price")
p("The weights of the model (from my Python copy of the model) show which features matter most, when all other features stay the same:")
table(
    ["Feature", "Weight", "Meaning"],
    [
        ["waterfront", "+276,331 $", "a house by the water costs about 276,000 $ more"],
        ["grade", "+60,281 $", "+1 point of quality adds about 60,000 $"],
        ["view", "+41,179 $", "+1 point of view adds about 41,000 $"],
        ["condition", "+24,512 $", "+1 point of condition adds about 25,000 $"],
        ["sqft_living", "+115 $", "+1 sqft of living area adds about 115 $"],
        ["zipcode", "up to +801,714 $", "the most expensive area (98039, Medina) vs area 98001"],
    ],
    [3, 3.5, 9.5],
)
p("Location, quality and size are the main drivers of the price. This matches the hypothesis.")

# 7
h1("7. Conclusions")
p("The Linear Regression model in Azure predicts house prices in King County with an average error of **75,058 $** and explains **83.4%** of the differences in price on new data. This is 2.2 times better than the example model in the task.")
p("**Main findings:**")
bullets(
    "Data preparation was more important than the algorithm. Zipcode as a category and removing 1.9% of outliers each lowered the error by about 25,000 $.",
    "Keeping almost all features was better than keeping only the most correlated ones.",
    "Location, quality and living area drive the price the most.",
)
p("**Limitations:**")
bullets(
    "The model predicts expensive houses too low, and a few cheap houses get a negative price.",
    "Houses over 1.75 M $ or over 5,102 sqft were removed, so the model should not be used for luxury houses.",
    "The data is only from 2014–2015 and only from King County.",
)
p("**Ideas for improvement:**")
bullets(
    "Predict **log(price)** instead of price. This reduces the skewness and stops negative predictions.",
    "Try **Boosted Decision Tree Regression** and compare it with Linear Regression in Evaluate Model.",
    "Use **Permutation Feature Importance** in Azure to see which features matter most.",
)
p("**Practical use.** The model can give a quick first price for a typical house, for example on a real estate website or in a bank. For expensive houses, a human expert is still needed.")


if __name__ == "__main__":
    br.build_docx(HERE / "REPORT_SHORT.docx")
    br.build_md(HERE / "REPORT_SHORT.md")
    print("ok")
