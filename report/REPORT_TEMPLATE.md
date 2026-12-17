# Predicting the Survival of Patients with Primary Biliary Cirrhosis: a Classification Model in Azure Machine Learning Designer

> **Каркас отчёта.** Word-версия с титульным листом: REPORT_TEMPLATE.docx. Текст пишешь сама на английском, подсказки потом удаляешь.

*Что написать: Как пользоваться: серые подсказки и жёлтые места [Your text] заменить своим текстом на английском, потом подсказки удалить. Таблицы и скриншоты уже с цифрами из Azure. Объём всего отчёта: 10–15 страниц. Подробный чек-лист: REPORT_CHECKLIST.md, все шаги и цифры: pipeline_steps/.*

---

## 1. Introduction and literature review

*Что написать: Почему эта тема: что такое первичный билиарный цирроз (PBC), почему важно предсказывать, умрёт ли пациент (приоритет на трансплантацию печени, наблюдение). Что уже известно из литературы: модель риска Mayo Clinic. Какой пробел закрывает проект (можно ли простой ML-моделью в Azure получить похожий результат). Мотивация: медицинская и практическая. 1–1,5 страницы.*

Цифры и факты: Источники ищешь и читаешь сама. Минимум: исходная статья Dickson et al. (1989) о модели Mayo для PBC (ссылка на странице датасета UCI) и страница самого датасета на UCI. Ссылки, которые сгенерировал AI, считаются плагиатом.

_Your text:_


---

## 2. Methodology

### 2.1 Objective and research questions

*Что написать: Цель проекта (научная / медицинская). Sharp question: вопрос, на который ответ — категория. Назвать target и features. Почему это supervised classification, а не regression.*

Цифры и факты: Sharp question: «Will this patient die during the study (D) or survive (C/CL)?» · target `Died` (1 = D, 0 = C или CL) · 13 признаков пациента · supervised (target известен) · classification (target — категория)

_Your text:_


### 2.2 Hypothesis

*Что написать: Гипотеза из литературы: какие признаки предсказывают смерть. Как будешь её проверять (Feature Selection + веса модели).*

Цифры и факты: По модели Mayo (Dickson et al., 1989; проверить в статье): Age, Bilirubin, Albumin, Prothrombin, Edema. Проверка: войдут ли они в топ Filter Based Feature Selection и сильно ли влияют в модели.

_Your text:_


### 2.3 Process, tools and data source

*Что написать: Работа идёт по CRISP-DM, и разделы отчёта ему соответствуют. Инструмент: Azure Machine Learning Designer. Откуда датасет (UCI, ссылка).*

Цифры и факты: CRISP-DM: Business understanding (разд. 1–2) → Data understanding (3) → Data preparation (4–5) → Modeling (6) → Evaluation (6) → Deployment (7) · датасет: UCI, Cirrhosis Patient Survival Prediction, https://archive.ics.uci.edu/dataset/878/cirrhosis+patient+survival+prediction+dataset-1

_Your text:_


---

## 3. Data understanding

### 3.1 Data source and stability

*Что написать: Кто, когда и зачем собрал данные. Ограничения и возможные смещения. Стабильность данных (high / medium / low) с объяснением: данные старые.*

Цифры и факты: Mayo Clinic, 1974–1984, клиническое испытание препарата D-penicillamine · 312 пациентов в испытании + 106 вне испытания (у них почти нет клинических показателей) · пациенты в основном женщины (F 374 из 418) · stability: high (10 лет наблюдений), но данным 40+ лет, лечение с тех пор изменилось

_Your text:_


### 3.2 Cases, features and target

*Шаблон (слайд 18): «The dataset contains N cases and M features. Raw dataset contains X numeric and Y string features.»*

Цифры и факты: 418 пациентов × 20 колонок · `Status`: C 232, D 161, CL 25 · новый target `Died` = 1 для D, 0 для C и CL · почему не 3 класса: CL всего 25 (6%), модель почти не научится его предсказывать; CL = пациент жив (получил трансплантацию) · ID и N_Days не признаки (N_Days = сколько дней наблюдали, это уже знание об исходе)

_Your text:_


### 3.3 Feature types

*Что написать: Таблица типов и какие типы неверные и во что их перевести.*

| Type | Columns | Problem / action |
|---|---|---|
| Identifier | ID | Not a feature → removed |
| Numeric, continuous | Age (days), Bilirubin, Cholesterol, Albumin, Copper, Alk_Phos, SGOT, Tryglicerides, Platelets, Prothrombin | OK |
| Numeric, ordinal | Stage (1–4) | Kept numeric: the order matters |
| String → categorical | Status (C/CL/D), Sex (F/M), Edema (N/S/Y) | Changed with Edit Metadata |
| String → categorical | Drug, Ascites, Hepatomegaly, Spiders | 25% missing → removed |
| Numeric, time | N_Days | Information about the outcome → removed |

_Your text:_


### 3.4 Descriptive statistics and distributions

*Что написать: Таблица числовых признаков (из Summarize Data в Azure, SD = Sample Standard Deviation). Затем интерпретация skewness и kurtosis хотя бы для 3–4 признаков по шаблону. Сверь цифры с Azure: в таблице расчёт в Python, он совпадал с Azure на проверенных шагах.*

| Feature | Missing | Min | Max | Mean | SD | Median | Skew. | Kurt. |
|---|---|---|---|---|---|---|---|---|
| Age (days) | 0 | 9,598 | 28,650 | 18,533 | 3,816 | 18,628 | 0.09 | −0.62 |
| Bilirubin | 0 | 0.3 | 28.0 | 3.22 | 4.41 | 1.40 | 2.72 | 8.07 |
| Cholesterol | 134 | 120 | 1,775 | 369.5 | 231.9 | 309.5 | 3.41 | 14.34 |
| Albumin | 0 | 1.96 | 4.64 | 3.50 | 0.42 | 3.53 | −0.47 | 0.57 |
| Copper | 108 | 4 | 588 | 97.6 | 85.6 | 73 | 2.30 | 7.62 |
| Alk_Phos | 106 | 289 | 13,862 | 1,983 | 2,140 | 1,259 | 2.99 | 9.66 |
| SGOT | 106 | 26.4 | 457.3 | 122.6 | 56.7 | 114.7 | 1.45 | 4.31 |
| Tryglicerides | 136 | 33 | 598 | 124.7 | 65.2 | 108 | 2.52 | 11.80 |
| Platelets | 11 | 62 | 721 | 257.0 | 98.3 | 251 | 0.63 | 0.86 |
| Prothrombin | 2 | 9.0 | 18.0 | 10.73 | 1.02 | 10.6 | 2.22 | 10.04 |
| Stage | 6 | 1 | 4 | 3.02 | 0.88 | 3 | −0.50 | −0.64 |

| Categorical feature | Missing | Categories (frequency) | Mode |
|---|---|---|---|
| Status | 0 | C 232, D 161, CL 25 | C |
| Sex | 0 | F 374, M 44 | F |
| Edema | 0 | N 354, S 44, Y 20 | N |
| Drug | 106 | D-penicillamine 158, Placebo 154 | D-penicillamine |
| Ascites | 106 | N 288, Y 24 | N |
| Hepatomegaly | 106 | Y 160, N 152 | Y |
| Spiders | 106 | N 222, Y 90 | N |

*Шаблон: «Bilirubin SKE = 2.72, which means … (positive skewness, right-skewed), whereas K = 8.07, which means … (leptokurtic).»*

Цифры и факты: Сильнее всего скошены вправо: Cholesterol 3.41, Alk_Phos 2.99, Bilirubin 2.72 (Mean 3.22 > Median 1.40) · Age почти симметричен (0.09) · Albumin и Stage слегка влево · Age в годах: 26–78, в среднем 50,7

**[Вставь 2–3 гистограммы из Azure: Preview data датасета → колонка → histogram. Например Bilirubin (скошен), Age (симметричен), Status (bar chart).]**

_Your text:_


### 3.5 Missing values and reliability

*Шаблон (слайд 35): «Missing values were found in N columns. Reliability ranges from … to …; the least reliable feature is …»*

Цифры и факты: Пропуски в 12 колонках из 20 · reliability = 1 − доля пропусков: от 0.67 (Tryglicerides) и 0.68 (Cholesterol) до 1.00 · у 106 пациентов (вне испытания) нет почти всех клинических показателей: отсюда 106 пропусков в Drug, Ascites, Hepatomegaly, Spiders, Alk_Phos, SGOT

_Your text:_


### 3.6 Outliers, errors and relationships

*Что написать: В каких признаках видны выбросы (по гистограммам и Z-score). Есть ли ошибки. Связи признаков со смертью объяснить с медицинской точки зрения; корреляция ≠ причинность.*

Цифры и факты: |z| > 3.29 в сырых данных: Alk_Phos 9, Bilirubin 8, Cholesterol 6, Copper 6, Prothrombin 4, SGOT 3, Tryglicerides 3, Albumin 2, Platelets 1; в Age нет · явных ошибок ввода нет: высокие значения медицински возможны при тяжёлой болезни

_Your text:_


---

## 4. Data preparation

*Что написать: Все шаги в порядке пайплайна: что, как, почему. Таблица ниже — основа, под ней объясни главные решения своими словами.*

| # | Azure module | What was done | Rows × cols |
|---|---|---|---|
| 1 | Summarize Data | Statistics of the raw data | 418 × 20 |
| 2 | Edit Metadata | Status → categorical | 418 × 20 |
| 3 | Convert to Indicator Values | Status → Status-C, Status-CL, Status-D | 418 × 22 |
| 4 | Select Columns in Dataset | Removed ID, N_Days, Drug, Ascites, Hepatomegaly, Spiders, Status-C, Status-CL | 418 × 14 |
| 5 | Clean Missing Data | 7 numeric columns: missing → median | 418 × 14 |
| 6 | Clean Missing Data | Stage missing → remove row (6 rows) | 412 × 14 |
| 7 | Edit Metadata | Sex, Edema → categorical | 412 × 14 |
| 8 | Edit Metadata | Status-D → Died, categorical (target) | 412 × 14 |
| 9 | Normalize Data | Z-score for 8 features with outliers | 412 × 14 |
| 10 | Clip Values + Clean Missing Data | Outliers in Bilirubin, Albumin, Prothrombin → remove row (12 rows) | 400 × 14 |
| 11 | Clip Values | Other 5 features: |z| > 3.29 → 3.29 (37 values) | 400 × 14 |
| 12 | Summarize Data | Check: 0 missing, all |z| ≤ 3.29 | 400 × 14 |

### 4.1 Target variable

Цифры и факты: Status → categorical → Convert to Indicator Values → оставили Status-D → переименовали в Died · Died = 1: 148 из 400 (37%) после подготовки

_Your text:_


### 4.2 Missing values

*Что написать: Почему колонки Drug, Ascites, Hepatomegaly, Spiders удалены, а не строки (лимит удаления строк). Почему медиана, а не среднее (асимметрия). Почему Stage — удаление строк.*

| Column | Missing (of 418) | Replaced with median |
|---|---|---|
| Cholesterol | 134 (32%) | 309.5 |
| Tryglicerides | 136 (33%) | 108 |
| Copper | 108 (26%) | 73 |
| Alk_Phos | 106 (25%) | 1,259 |
| SGOT | 106 (25%) | 114.7 |
| Platelets | 11 (3%) | 251 |
| Prothrombin | 2 (0.5%) | 10.6 |

Цифры и факты: Удаление 106 строк = 25% > лимита 10% → удалили 4 категориальные колонки · Stage: 6 строк удалено (1,4%) → 412 строк · недостаток медианы: у Cholesterol и Tryglicerides треть значений одинаковая, сигнал размыт

_Your text:_


### 4.3 Data types

Цифры и факты: Status, Sex, Edema: string → categorical (Edit Metadata) · Stage оставлен числовым: порядковая шкала 1 < 2 < 3 < 4

_Your text:_


### 4.4 Normalization and outliers

*Что написать: Зачем Z-score и почему только для 8 признаков. Порог ±3.29. Почему в признаках гипотезы строки удалены, а в остальных значения ограничены (hypothesis-driven + лимит строк). Сколько строк было и осталось.*

Цифры и факты: Z-score для Bilirubin, Cholesterol, Albumin, Copper, Alk_Phos, SGOT, Tryglicerides, Prothrombin; Age и Platelets без выбросов → не нормализованы · удалено 12 строк: Bilirubin 8, Prothrombin 4, Albumin 2 · ограничено 37 значений: Alk_Phos 11, Cholesterol 9, Copper 7, Tryglicerides 6, SGOT 4 · если бы удаляли во всех признаках: 53 строки (12,7%) > лимита · итог: 418 → 400 строк, удалено 18 (4,3%)

_Your text:_


### 4.5 Steps not used

Цифры и факты: Group Data into Bins не применяли: модели работают с непрерывными признаками, биннинг теряет информацию, дерево само находит границы, Stage уже шкала 1–4

_Your text:_


---

## 5. Feature selection

*Шаблон (слайд 94): «Relevant features for the model were selected using … feature scoring method. Based on the analysis, N features with the highest … were selected: …»*

*Что написать: Метод и почему не Pearson (target категориальный). Таблица оценок из Azure. Сколько признаков выбрали и почему 8. Связь с гипотезой. Тонкая граница SGOT / Alk_Phos.*

| Rank | Feature | Chi-squared (Azure) | Selected |
|---|---|---|---|
| 1 | Bilirubin | 85.970 | ✓ |
| 2 | Prothrombin | 82.324 | ✓ |
| 3 | Copper | 53.791 | ✓ |
| 4 | Stage | 40.385 | ✓ |
| 5 | Albumin | 36.621 | ✓ |
| 6 | Edema | 34.067 | ✓ |
| 7 | Age | 28.347 | ✓ |
| 8 | SGOT | 25.812 | ✓ |
| 9 | Alk_Phos | 25.475 | – |
| 10 | Platelets | 15.708 | – |
| 11 | Cholesterol | 14.667 | – |
| 12 | Tryglicerides | 12.014 | – |
| 13 | Sex | 5.619 | – |

Цифры и факты: Filter Based Feature Selection, ChiSquared, target Died, 8 признаков · итог 400 × 9 · все 5 признаков гипотезы в топ-8 · SGOT 25.81 против Alk_Phos 25.47: почти равны · Cholesterol и Tryglicerides внизу (треть значений = медиана)

_Your text:_


---

## 6. Modelling and evaluation

### 6.1 Choice of algorithms

*Что написать: Supervised classification, Two-Class. Почему два алгоритма. Пройтись по критериям выбора (занятие 9): accuracy, training time, linearity, parameters, features. Как работает каждый, плюсы и минусы для нашего датасета.*

| Criterion | Two-Class Logistic Regression | Two-Class Boosted Decision Tree |
|---|---|---|
| Accuracy | good on small data | often higher, but overfits easily on 400 rows |
| Training time | seconds | seconds |
| Linearity | assumes a linear boundary | finds non-linear patterns and cut-offs |
| Parameters | few (L1, L2 = 1) | many (20 leaves, 10 samples, rate 0.2, 100 trees) |
| Interpretation | weights show each feature's effect | harder to explain |

_Your text:_


### 6.2 Pipeline and data split

![Figure 1. The whole pipeline in Azure ML Designer; all modules completed successfully.](../screenshots/pipeline_full.png)

*Figure 1. The whole pipeline in Azure ML Designer; all modules completed successfully.*

*Что написать: Шаги Split Data → Train Model → Score Model → Evaluate Model. Зачем train и test (overfitting). Настройки Split Data и почему stratified.*

Цифры и факты: Split Rows 0.75 (как на занятии) · randomized, seed 123 · stratified по Died: в test 37 умерших из 100 (37%, как во всём датасете) · train 300, test 100 · Label column = Died · обе модели с настройками по умолчанию, одинаковые train/test

_Your text:_


### 6.3 Scored Labels and Scored Probabilities

*Что написать: Что добавляет Score Model: Scored Probabilities (вероятность смерти 0–1) и Scored Labels (1, если вероятность ≥ 0.5). Как ведут себя колонки: у LR вероятности по всей шкале, у дерева почти все ≤ 0.1 или ≥ 0.9.*

Цифры и факты: Дерево: 47 из 100 пациентов с вероятностью ≤ 0.1 и 29 с ≥ 0.9 → «слишком уверено» · LR: вероятности распределены по всей шкале · LR предсказала «умрёт» 36 пациентам (25 верно), в test умерло 37

_Your text:_


### 6.4 Results

![Figure 2. Evaluate Model, left port: Two-Class Logistic Regression (blue) compared with Boosted Decision Tree (green).](../screenshots/evaluate_left_port_lr.png)

*Figure 2. Evaluate Model, left port: Two-Class Logistic Regression (blue) compared with Boosted Decision Tree (green).*

| Metric | Logistic Regression | Boosted Decision Tree |
|---|---|---|
| Accuracy | 0.770 | 0.700 |
| Precision | 0.694 | 0.581 |
| Recall | 0.676 | 0.676 |
| F1 Score | 0.685 | 0.625 |
| AUC | 0.816 | 0.809 |
| TP / FN / FP / TN | 25 / 12 / 11 / 52 | 25 / 12 / 18 / 45 |

*Что написать: Главное за что ставят оценку: объяснить каждую метрику и почему значение хорошее или плохое. Confusion matrix: что значит каждая клетка в медицине (FN самая опасная). Почему одной Accuracy мало.*

Цифры и факты: Baseline «все живы»: Accuracy 0.63, Recall 0 → Accuracy одна вводит в заблуждение · обе модели нашли 25 из 37 умерших, разница в ложных тревогах (11 против 18) · AUC 0.816: 0.5 = случайно, 1 = идеально · выбрана Logistic Regression

_Your text:_


### 6.5 Threshold

*Что написать: Что такое порог, как он меняет Precision и Recall. Какой порог лучше для медицины и почему. Оговорка: порог подобран по тем же test-данным.*

| Threshold | Accuracy | Precision | Recall | F1 | Deaths found (of 37) | False alarms |
|---|---|---|---|---|---|---|
| 0.3 | 0.75 | 0.620 | 0.838 | 0.713 | 31 | 19 |
| 0.4 | 0.78 | 0.667 | 0.811 | 0.732 | 30 | 15 |
| 0.5 (default) | 0.77 | 0.694 | 0.676 | 0.685 | 25 | 11 |
| 0.6 | 0.74 | 0.720 | 0.486 | 0.581 | 18 | 7 |

Цифры и факты: Logistic Regression, Left port, таблица Score bin в Evaluate Model · порог 0.4: +5 найденных умерших ценой +4 ложных тревог, пропущенных 7 вместо 12, лучший F1

_Your text:_


### 6.6 Hypothesis check

*Что написать: Подтвердилась ли гипотеза: на этапе отбора признаков и в модели. Честно написать, если частично.*

Цифры и факты: Отбор: все 5 признаков гипотезы в топ-8 · модель: признаки гипотезы на месте, но Albumin мало добавляет, когда в модели уже есть Bilirubin и Prothrombin (по проверке в Python; в Azure веса LR не смотрели)

_Your text:_


---

## 7. Conclusions

*Что написать: Главные выводы (2–3), ограничения, следующие шаги, где можно применить (Deployment в CRISP-DM). 1–1,5 страницы.*

Цифры и факты: Ограничения: 400 пациентов, данные 1974–1984, в основном женщины, у 106 пациентов нет клинических данных, медианой заполнена треть Cholesterol и Tryglicerides, порог 0.4 выбран по test · улучшения: кросс-валидация, больше данных, Tune Model Hyperparameters, Permutation Feature Importance, порог на отдельной выборке · применение: инструмент оценки риска для врача, приоритет на трансплантацию (не вместо врача)

_Your text:_


---

## References

*Что написать: Только источники, которые ты сама нашла и прочитала. Формат APA или другой единый стиль.*

Цифры и факты: Минимум: страница датасета на UCI · Dickson et al. (1989) — найти, прочитать и оформить по-настоящему · материалы курса, если на них ссылаешься

_Your text:_

