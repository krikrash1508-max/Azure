# House Sales in King County, USA: Predicting House Prices with Linear Regression

> **Каркас для самостоятельной попытки.** Под каждым заголовком: что написать (по-русски, курсивом), цифры-подсказки и место для текста на английском.
> Титульный лист: возьмите первую страницу из REPORT.docx и впишите своё имя и номер студента.
> Готовый вариант для сравнения: [REPORT.docx](REPORT.docx) (или [REPORT.md](REPORT.md)). Лучше открывать его **после** того, как напишете свой.
> Все цифры: [README.md](README.md). Скриншоты: папка `screenshots/`.

---

## 1. Objective

*Что предсказываем, зачем, какой это тип задачи (supervised, regression — почему не classification), какой target, какой алгоритм. Какие две метрики и в какую сторону их улучшаем.*

Подсказки: target `price` (USD) · Linear Regression · MAE → min, R² → max · пример из задания: MAE = 167,365 $

_Your text:_



---

## 2. Data exploration

### 2.1 Number of cases and features
*Сколько строк и колонок, сколько из них target и сколько features. За какой период продажи. Есть ли дубликаты.*

Подсказки: 21,613 строк · 21 колонка (1 target + 20 features) · 02.05.2014 – 27.05.2015 · 177 повторяющихся `id` (один дом продан дважды)

_Your text:_



### 2.2 Feature types
*Таблица: string / categorical / binary / numeric discrete / numeric continuous. Какие типы «неправильные» и во что их перевести.*

Подсказки: `id`, `date` → string · `zipcode` = число, но на самом деле категория (70 районов) · `waterfront` 0/1 · `yr_renovated = 0` значит «не было ремонта»

| Type | Columns | Comment |
|---|---|---|
| | | |
| | | |

_Your text:_



### 2.3 Distribution of features
*Таблица Min, Max, Mean, SD, Median (+ skewness, kurtosis) хотя бы для price и главных признаков. Затем 3–5 наблюдений: что скошено, что сосредоточено на 0 и т.п.*

Подсказки: price SKE = 4.02, K = 34.58, M = 540,088, Md = 450,000 · sqft_lot SKE = 13.06 · view = 0 у 90% домов · yr_built почти симметричен (−0.47)
Шаблон: *«Price SKE = …, which means … (right-skewed), whereas K = …, which means … (leptokurtic).»*

| Feature | Min | Max | Mean | SD | Median | Skewness | Kurtosis |
|---|---|---|---|---|---|---|---|
| price | | | | | | | |
| | | | | | | | |

_Your text:_



### 2.4 Relationships with the target (optional)
*Какие признаки сильнее всего связаны с price. Не забыть: correlation ≠ causation.*

Подсказки: sqft_living r = .70 · grade .67 · yr_built .05 · condition .04

_Your text:_



### 2.5 Reliability of the dataset
*Есть ли пропуски (reliability = 1 − доля пропусков). Ошибки в данных. Дубли информации. Выбросы. Насколько данные актуальны (stability). Итоговая оценка надёжности.*

Подсказки: пропусков 0 · bedrooms = 33 при 1,620 sqft — ошибка · `sqft_living = sqft_above + sqft_basement` в 100% строк · данные 2014–2015

_Your text:_



---

## 3. Data preparation

*Каждый модуль: что сделали, как настроили, зачем, сколько строк/колонок стало. Удобно таблицей.*

| # | Module | What | Why | Rows × columns |
|---|---|---|---|---|
| 1 | Summarize Data | | | |
| 2 | Apply Math Operation | | | 21,613 × 22 |
| 3 | Select Columns in Dataset | | | 21,613 × 17 |
| 4 | Edit Metadata | | | |
| 5–7 | Clip Values × 3 | | | |
| 8 | Clean Missing Data | | | 21,192 × 17 |
| 9 | Convert to Indicator Values | | | 21,192 × 86 |

*Выбросы отдельным абзацем: метод, порог, как посчитали число, почему нет нижнего порога, сколько строк удалено (% от всех), как изменилась price.*

Подсказки: Z-score ±3.29 SD · 540,088 + 3.29 × 367,127 = 1,747,936 · sqft_living порог 5,102 · удалено 421 строка = 1.9% · price skewness 4.02 → 1.49, SD 367,127 → 264,057

*Что сознательно НЕ делали и почему (по одной фразе): Normalize Data, bins, заполнение пропусков.*

_Your text:_



---

## 4. Feature selection

*Метод (какой и почему). Какие колонки убрали и почему. Почему не отбирали по Pearson — с доказательством из таблицы. Итог: сколько признаков и какие.*

Подсказки: топ-5 по корреляции MAE 161,080 $ · топ-8 154,534 $ · все признаки + zipcode ≈ 75,000 $ · zipcode = −25,000 $ к MAE · итог 16 признаков → 85 входов (zipcode = 70 колонок) + price = 86

_Your text:_



---

## 5. Model

### 5.1 Choice of algorithm
*Почему Linear Regression подходит: пройтись по критериям выбора алгоритма с лекции 10 (сл. 8): accuracy, training time, linearity, number of parameters, number of features.*

_Your text:_



### 5.2 How Linear Regression works
*Формула price = b0 + b1·x1 + … + bn·xn + ε; что такое intercept, вес, residual; что делает Ordinary Least Squares (сл. 15–19).*

_Your text:_



### 5.3–5.4 Pipeline and Split Data
*Скриншот пайплайна. Настройки Split Data: доли, seed, зачем test set (overfitting), зачем seed (воспроизводимость), почему без stratified. Как работает Linear Regression одной-двумя фразами.*

Подсказки: 75/25 · seed 123 · train 15,894 / test 5,298 · OLS, intercept

![Whole pipeline](screenshots/pipeline.png)

![Split Data properties](screenshots/split_data_properties.png)

_Your text:_



---

## 6. Evaluation

![Evaluate Model](screenshots/evaluate_model.png)

*Каждую метрику объяснить: что она значит и что значит наше значение. Сравнить с примером из задания. Главное — R², его надо проинтерпретировать.*

Подсказки: MAE 75,057.80 · RMSE 107,616.64 · RSE 0.166 · RAE 0.376 · R² 0.834 · средняя цена в тесте 508,824 · 167,365 / 75,058 = 2.2 раза

| Metric | Value | What it means |
|---|---|---|
| MAE | | |
| RMSE | | |
| Relative Squared Error | | |
| Relative Absolute Error | | |
| R² | | |

_Your text:_



### The Scored Labels column
*What it does and how it behaves: что это за колонка, сравнить с настоящей price (mean, SD, min, max), где модель ошибается сильнее, есть ли невозможные значения.*

Подсказки: ошибка по диапазонам цены: до 300k ≈ 57,000 $, больше 1 M ≈ 253,000 $ (занижает на ≈ 241,000 $) · mean 510,294 vs 508,824 · SD 240,899 vs 264,151 · max 1.45 M vs 1.74 M · min **−128,799** · дом 775,000 → 571,424

![Scored Labels](screenshots/scored_labels.png)

_Your text:_



---

### 6.4 Which features drive the price (optional)
*Какие признаки сильнее всего влияют на цену и в какую сторону (веса модели).*

Подсказки (Python-копия модели): waterfront +276,331 $ · grade +60,281 $ за ступень · view +41,179 $ · sqft_living +115 $ за sqft · bedrooms −8,388 $ · zipcode 98039 до +801,714 $

_Your text:_



---

## 7. Conclusions

*Главный результат одной фразой. Что дало больший эффект. Ограничения (2–3). Что можно улучшить (2–3).*

Подсказки: log(price) · Boosted Decision Tree Regression · Permutation Feature Importance · модель не для домов > 1.75 M $

_Your text:_


