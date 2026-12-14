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
10 Clip Values (±3.29 → Threshold)            412 × 14   54 экстремальных значения → граница ±3.29
 ├─► 11 Summarize Data                        ← проверка: пропусков 0, |z| ≤ 3.29
 ▼
12 Filter Based Feature Selection (Chi-squared, top 8)   412 × 9  → дальше Split Data и модель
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
| 10 | [10_clip_values.md](10_clip_values.md) | Clip Values: выбросы |
| 11 | [11_summarize_after_preparation.md](11_summarize_after_preparation.md) | Summarize Data (после подготовки) |
| 12 | [12_feature_selection.md](12_feature_selection.md) | Filter Based Feature Selection |

## Итог по строкам и колонкам

| После шага | Строк | Колонок | Удалено строк всего |
|---|---|---|---|
| Исходный датасет | 418 | 20 | 0 |
| 02 Select Columns #1 | 418 | 14 | 0 |
| 03 Clean Missing (Stage) | 412 | 14 | 6 (1,4%) |
| 06 Convert to Indicator Values | 412 | 16 | 6 |
| 08 Edit Metadata #2 | 412 | 14 | 6 |
| 10 Clip Values | 412 | 14 | **6 (1,4%), лимит 10% соблюдён** |
| 12 Feature Selection | 412 | 9 (8 признаков + `Died`) | 6 |

## Главные решения (коротко)

1. **Target `Died`:** 1 = умер (D), 0 = жив (C или CL). CL всего 25 случаев, поэтому не делаем 3 класса. → шаги 06–08
2. **Пропуски:** удаляем 4 категориальные колонки (по 25% пропусков), в 7 числовых ставим медиану, удаляем 6 строк без Stage. → шаги 02–04
3. **Выбросы:** не удаляем строки, а заменяем значения на границу ±3.29 SD (Clip Values → Threshold). Если удалять, как на уроке, ушло бы 47 строк (вместе с Stage 12,7% > 10%), а среди них 66% умерших против 35% в остальных данных. Модель потеряла бы самых тяжёлых пациентов. → шаги 09–10
4. **Нормализуем только 8 признаков с выбросами**, Age и Platelets не трогаем (слайды 62–63). → шаг 09
5. **Feature selection: Chi-squared**, потому что target категориальный и Pearson не подходит (слайд 93). → шаг 12

## Советы по запуску
- Собрать весь пайплайн в Designer и запустить **одним job** (Submit). Jobs идут 2–60 минут, поэтому лучше меньше, но крупнее (занятие 7–8, сл. 27).
- Результаты смотреть в **Pipelines → job → модуль → Preview data**, а не в Designer (сл. 28).
- Для отчёта сделать скриншоты: весь пайплайн с зелёными галочками, оба Summarize Data, результат Feature Selection.
