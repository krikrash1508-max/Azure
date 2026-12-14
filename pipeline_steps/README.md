# Пайплайн Cirrhosis в Azure ML Designer: от загрузки данных до feature selection

В этой папке описан каждый модуль пайплайна: **что делаем, как настроить в Azure, что изменилось и зачем**.
Цифры заранее посчитаны в Python ([analysis/pipeline_check.py](../analysis/pipeline_check.py), вывод в [analysis/output.txt](../analysis/output.txt)), чтобы потом сверить их с Azure.
**В отчёт пишем цифры из Azure.** Они могут немного отличаться: Azure использует свои формулы SD, skewness, kurtosis и Chi-squared.

## Порядок модулей

```
cirrhosis.csv (418 × 20)
 ├─► 01 Summarize Data                        ← описательная статистика сырых данных
 ▼
02 Select Columns in Dataset #1               418 × 14   убрали ID, N_Days, Drug, Ascites, Hepatomegaly, Spiders
03 Clean Missing Data #1 (Stage)              412 × 14   удалили 6 строк без Stage
04 Clean Missing Data #2 (медиана)            412 × 14   7 числовых колонок: пропуски → медиана
05 Edit Metadata #1                           412 × 14   Status, Sex, Edema → categorical
06 Convert to Indicator Values (Status)       412 × 16   Status → Status-C, Status-CL, Status-D
07 Select Columns in Dataset #2               412 × 14   убрали Status-C, Status-CL
08 Edit Metadata #2                           412 × 14   Status-D → Died (categorical) = target
09 Normalize Data (ZScore)                    412 × 14   8 признаков с выбросами → z-score
10 Clip Values #1 (→ Missing)                 412 × 14   выбросы в Bilirubin, Albumin, Prothrombin → пусто
   + Clean Missing Data #3 (Remove row)       400 × 14   удалили 12 строк с выбросами (гипотеза)
11 Clip Values #2 (±3.29 → Threshold)         400 × 14   остальные 5 признаков: 37 значений → граница ±3.29
 ├─► 12 Summarize Data                        ← проверка: пропусков 0, |z| ≤ 3.29
 ▼
13 Filter Based Feature Selection (Chi-squared, top 8)   400 × 9  → дальше Split Data и модель
```

## Файлы

| # | Файл | Модуль |
|---|------|--------|
| 00 | [00_upload_dataset.md](00_upload_dataset.md) | Загрузка датасета в Azure |
| 01 | [01_summarize_data.md](01_summarize_data.md) | Summarize Data (сырые данные) |
| 02 | [02_select_columns_1.md](02_select_columns_1.md) | Select Columns in Dataset #1 |
| 03 | [03_clean_missing_stage.md](03_clean_missing_stage.md) | Clean Missing Data #1: удаление строк |
| 04 | [04_clean_missing_median.md](04_clean_missing_median.md) | Clean Missing Data #2: медиана |
| 05 | [05_edit_metadata_types.md](05_edit_metadata_types.md) | Edit Metadata #1: типы |
| 06 | [06_convert_to_indicator_values.md](06_convert_to_indicator_values.md) | Convert to Indicator Values |
| 07 | [07_select_columns_2.md](07_select_columns_2.md) | Select Columns in Dataset #2 |
| 08 | [08_edit_metadata_target.md](08_edit_metadata_target.md) | Edit Metadata #2: target `Died` |
| 09 | [09_normalize_data.md](09_normalize_data.md) | Normalize Data (Z-score) |
| 10 | [10_remove_outliers_hypothesis.md](10_remove_outliers_hypothesis.md) | Clip Values #1 + Clean Missing Data #3: удаление выбросов (гипотеза) |
| 11 | [11_clip_values_threshold.md](11_clip_values_threshold.md) | Clip Values #2: остальные выбросы → порог |
| 12 | [12_summarize_after_preparation.md](12_summarize_after_preparation.md) | Summarize Data (после подготовки) |
| 13 | [13_feature_selection.md](13_feature_selection.md) | Filter Based Feature Selection |

## Итог по строкам и колонкам

| После шага | Строк | Колонок | Удалено строк всего |
|---|---|---|---|
| Исходный датасет | 418 | 20 | 0 |
| 02 Select Columns #1 | 418 | 14 | 0 |
| 03 Clean Missing (Stage) | 412 | 14 | 6 (1,4%) |
| 06 Convert to Indicator Values | 412 | 16 | 6 |
| 08 Edit Metadata #2 | 412 | 14 | 6 |
| 10 Удаление выбросов (гипотеза) | 400 | 14 | 18 (4,3%) |
| 11 Clip Values #2 | 400 | 14 | **18 (4,3%), лимит 5–10% соблюдён** |
| 13 Feature Selection | 400 | 9 (8 признаков + `Died`) | 18 |

## Главные решения (коротко)

1. **Target `Died`:** 1 = умер (D), 0 = жив (C или CL). CL всего 25 случаев, поэтому не делаем 3 класса. → шаги 06–08
2. **Пропуски:** удаляем 4 категориальные колонки (по 25% пропусков), в 7 числовых ставим медиану, удаляем 6 строк без Stage. → шаги 02–04
3. **Выбросы (hypothesis-driven, сл. 48 и 76):** гипотеза из исследования Mayo Clinic: смерть предсказывают Age, Bilirubin, Albumin, Prothrombin, Edema. В числовых признаках гипотезы выбросы **удаляем, как на уроке** (12 строк). В остальных 5 признаках **ограничиваем порогом** ±3.29 (Clip Values → Threshold, сл. 72). Если удалять выбросы во всех признаках, ушло бы 53 строки из 418 (12,7%) — больше лимита преподавателя 5–10%. Для сравнения: на уроке удалили 7 строк из 205 (3,4%), из них 5 из-за выбросов. → шаги 09–11
4. **Нормализуем только 8 признаков с выбросами**, Age и Platelets не трогаем (слайды 62–63). → шаг 09
5. **Feature selection: Chi-squared**, потому что target категориальный и Pearson не подходит (слайд 93). → шаг 12

## Советы по запуску
- Собрать весь пайплайн в Designer и запустить **одним job** (Submit). Jobs идут 2–60 минут, поэтому лучше меньше, но крупнее (занятие 7–8, сл. 27).
- Результаты смотреть в **Pipelines → job → модуль → Preview data**, а не в Designer (сл. 28).
- Для отчёта сделать скриншоты: весь пайплайн с зелёными галочками, оба Summarize Data, результат Feature Selection.
