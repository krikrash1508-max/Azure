# Пайплайн Cirrhosis в Azure ML Designer: от загрузки данных до оценки модели

В этой папке описан каждый модуль пайплайна, **в том порядке, как он стоит на холсте Azure** (в скобках — имя модуля на холсте): **что делаем, как настроить в Azure, что изменилось и зачем**.
Цифры заранее посчитаны в Python ([analysis/pipeline_check.py](../analysis/pipeline_check.py), вывод в [analysis/output.txt](../analysis/output.txt)), чтобы потом сверить их с Azure.
**В отчёт пишем цифры из Azure.** Они могут немного отличаться: Azure использует свои формулы SD, skewness, kurtosis и Chi-squared.

## Порядок модулей

```
cirrhosis.csv (418 × 20)
 ├─► 01 Summarize Data                        ← описательная статистика сырых данных
 ▼
02 Edit Metadata #1                           418 × 20   Status → categorical
03 Convert to Indicator Values (Status)       418 × 22   Status → Status-C, Status-CL, Status-D
04 Select Columns in Dataset                  418 × 14   убрали ID, N_Days, Drug, Ascites, Hepatomegaly, Spiders, Status-C, Status-CL
05 Clean Missing Data #1 (медиана)            418 × 14   7 числовых колонок: пропуски → медиана
06 Clean Missing Data #2 (Stage)              412 × 14   удалили 6 строк без Stage
07 Edit Metadata #2                           412 × 14   Sex, Edema → categorical
08 Edit Metadata #3                           412 × 14   Status-D → Died (categorical) = target
09 Normalize Data (ZScore)                    412 × 14   8 признаков с выбросами → z-score
10 Clip Values #1 (→ Missing)                 412 × 14   выбросы в Bilirubin, Albumin, Prothrombin → пусто
   + Clean Missing Data #3 (Remove row)       400 × 14   удалили 12 строк с выбросами (гипотеза)
11 Clip Values #2 (±3.29 → Threshold)         400 × 14   остальные 5 признаков: 37 значений → граница ±3.29
 ├─► 12 Summarize Data                        ← проверка: пропусков 0, |z| ≤ 3.29
 ▼
13 Filter Based Feature Selection (Chi-squared, top 8)   400 × 9
 ▼
14 Split Data (0.75, stratified по Died, seed 123)  train 300 │ test 100
 │                                                         │
15A Two-Class Logistic Regression ─► 16 Train Model #1 ◄── train ──► 17 Score Model #1 ◄── test
15B Two-Class Boosted Decision Tree ─► 16 Train Model #2 ◄── train ──► 17 Score Model #2 ◄── test
                                                                      │
18 Evaluate Model (левый вход: LR, правый: BDT)  ◄───────────────────────┘
```

ML-цифры заранее посчитаны в [analysis/ml_check.py](../analysis/ml_check.py), вывод в [analysis/ml_output.txt](../analysis/ml_output.txt).

## Файлы

| # | Файл | Модуль |
|---|------|--------|
| 00 | [00_upload_dataset.md](00_upload_dataset.md) | Загрузка датасета в Azure |
| 01 | [01_summarize_data.md](01_summarize_data.md) | Summarize Data (сырые данные) |
| 02 | [02_edit_metadata_status.md](02_edit_metadata_status.md) | Edit Metadata #1: Status → categorical (`edit_metadata`) |
| 03 | [03_convert_to_indicator_values.md](03_convert_to_indicator_values.md) | Convert to Indicator Values |
| 04 | [04_select_columns.md](04_select_columns.md) | Select Columns in Dataset |
| 05 | [05_clean_missing_median.md](05_clean_missing_median.md) | Clean Missing Data #1: медиана (`clean_missing_data`) |
| 06 | [06_clean_missing_stage.md](06_clean_missing_stage.md) | Clean Missing Data #2: удаление строк без Stage (`clean_missing_data_1`) |
| 07 | [07_edit_metadata_types.md](07_edit_metadata_types.md) | Edit Metadata #2: Sex, Edema → categorical (`edit_metadata_1`) |
| 08 | [08_edit_metadata_target.md](08_edit_metadata_target.md) | Edit Metadata #3: target `Died` (`edit_metadata_2`) |
| 09 | [09_normalize_data.md](09_normalize_data.md) | Normalize Data (Z-score) |
| 10 | [10_remove_outliers_hypothesis.md](10_remove_outliers_hypothesis.md) | Clip Values #1 + Clean Missing Data #3: удаление выбросов (гипотеза) |
| 11 | [11_clip_values_threshold.md](11_clip_values_threshold.md) | Clip Values #2: остальные выбросы → порог |
| 12 | [12_summarize_after_preparation.md](12_summarize_after_preparation.md) | Summarize Data (после подготовки) |
| 13 | [13_feature_selection.md](13_feature_selection.md) | Filter Based Feature Selection |
| 14 | [14_split_data.md](14_split_data.md) | Split Data 75/25, stratified |
| 15 | [15_two_class_models.md](15_two_class_models.md) | Two-Class Logistic Regression + Two-Class Boosted Decision Tree |
| 16 | [16_train_model.md](16_train_model.md) | Train Model ×2 |
| 17 | [17_score_model.md](17_score_model.md) | Score Model ×2 (Scored Labels, Scored Probabilities) |
| 18 | [18_evaluate_model.md](18_evaluate_model.md) | Evaluate Model: сравнение двух моделей |

## Итог по строкам и колонкам

| После шага | Строк | Колонок | Удалено строк всего |
|---|---|---|---|
| Исходный датасет | 418 | 20 | 0 |
| 03 Convert to Indicator Values | 418 | 22 | 0 |
| 04 Select Columns | 418 | 14 | 0 |
| 06 Clean Missing (Stage) | 412 | 14 | 6 (1,4%) |
| 08 Edit Metadata #3 | 412 | 14 | 6 |
| 10 Удаление выбросов (гипотеза) | 400 | 14 | 18 (4,3%) |
| 11 Clip Values #2 | 400 | 14 | **18 (4,3%), лимит 5–10% соблюдён** |
| 13 Feature Selection | 400 | 9 (8 признаков + `Died`) | 18 |
| 14 Split Data | 300 train / 100 test | 9 | 18 |

## Главные решения (коротко)

1. **Target `Died`:** 1 = умер (D), 0 = жив (C или CL). CL всего 25 случаев, поэтому не делаем 3 класса. → шаги 02–04, 08
2. **Пропуски:** удаляем 4 категориальные колонки (по 25% пропусков), в 7 числовых ставим медиану, удаляем 6 строк без Stage. → шаги 04–06
3. **Выбросы (hypothesis-driven, сл. 48 и 76):** гипотеза из исследования Mayo Clinic: смерть предсказывают Age, Bilirubin, Albumin, Prothrombin, Edema. В числовых признаках гипотезы выбросы **удаляем, как на уроке** (12 строк). В остальных 5 признаках **ограничиваем порогом** ±3.29 (Clip Values → Threshold, сл. 72). Если удалять выбросы во всех признаках, ушло бы 53 строки из 418 (12,7%) — больше лимита преподавателя 5–10%. Для сравнения: на уроке удалили 7 строк из 205 (3,4%), из них 5 из-за выбросов. → шаги 09–11
4. **Нормализуем только 8 признаков с выбросами**, Age и Platelets не трогаем (слайды 62–63). → шаг 09
5. **Feature selection: Chi-squared**, потому что target категориальный и Pearson не подходит (слайд 93). → шаг 13
6. **Group Data into Bins не делаем.** На уроке это дополнительный шаг (сл. 77, 82), в требованиях курса «if applicable». Logistic Regression и Boosted Decision Tree работают с непрерывными признаками, а корзины теряют информацию (билирубин 1.2 и 2.9 попали бы в одну группу). Дерево само находит лучшие границы. Выбросы уже обработаны (шаги 10–11), Stage уже порядковая шкала 1–4. В отчёте: одна фраза, что discretization рассматривали и сознательно не применяли.

## Советы по запуску
- Собрать весь пайплайн в Designer и запустить **одним job** (Submit). Jobs идут 2–60 минут, поэтому лучше меньше, но крупнее (занятие 7–8, сл. 27).
- Результаты смотреть в **Pipelines → job → модуль → Preview data**, а не в Designer (сл. 28).
- Для отчёта нужен **один** полностраничный скриншот всего пайплайна с зелёными галочками (Course Requirements, п. 4). Делать его **после ML**, когда пайплайн готов целиком. Summarize Data и Feature Selection не скриншотить, а выписать своей таблицей (см. REPORT_CHECKLIST.md).
