# King County: что мне сделать

Домашка занятия 10 (Linear Regression), **для себя, не сдаётся**. Готовый отчёт: [REPORT.md](REPORT.md), каркас для самостоятельной попытки: [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md).
Подробные настройки каждого модуля: [README.md](README.md), раздел 4 (номера шагов те же).

## A. Собрать pipeline в Azure

- [ ] 0. Загрузить датасет (Tabular; в Schema `id`, `date`, `zipcode` → String). ✅ 21 613 × 21
- [ ] 1. Summarize Data #1
- [ ] 2. Apply Math Operation: Subtract, Constant 2026, Append, `yr_built` (уже сделано на уроке). Посмотреть точное имя новой колонки. ✅ 22 колонки
- [ ] 3. Select Columns: Exclude `id`, `date`, `sqft_above`, `sqft_basement`, `yr_built`. ✅ 17 колонок
- [ ] 4. Edit Metadata: `zipcode` → String + Make categorical
- [ ] 5. Clip Values #1: `price`, ClipPeaks, Constant upper **1747936**, peaks → Missing
- [ ] 6. Clip Values #2: `sqft_living`, upper **5102**, → Missing
- [ ] 7. Clip Values #3: `bedrooms`, upper **30**, → Missing
- [ ] 8. Clean Missing Data: `price`, `sqft_living`, `bedrooms`, Remove entire row. ✅ 21 192 строки
- [ ] 9. Convert to Indicator Values: `zipcode`, Overwrite ✓. ✅ 86 колонок
- [ ] 10. Summarize Data #2 (по желанию)
- [ ] 11. Split Data: 0.75, Randomized ✓, Random seed записать: ____
- [ ] 12. Linear Regression (по умолчанию) + Train Model, label `price`
- [ ] 13. Score Model (правый выход Split Data)
- [ ] 14. Evaluate Model
- [ ] Submit, дождаться зелёных галочек. Ожидаемо MAE ≈ 75 000 $, R² ≈ .83

Если цифры не сходятся или модуль красный — прислать Claude скриншот / текст ошибки.

## B. Скриншоты

- [ ] Весь pipeline (все модули зелёные)
- [ ] Свойства Split Data
- [ ] Evaluation results (Evaluate Model)
- [ ] Для себя (не в отчёт): Summarize Data #1 и #2 — цифры перенести в таблицу

## C. Прислать Claude на проверку

- [ ] Результаты Summarize Data #1 (сверить с Python)
- [ ] Число строк после шага 8 и колонок после шага 9
- [ ] Evaluation results (MAE, RMSE, R²)

## D. Написать отчёт (своими словами)

- [ ] Data exploration: 21 613 строк, 21 колонка; типы признаков; распределения (price skew 4.02); надёжность (пропусков нет, ошибка bedrooms = 33)
- [ ] Data preparation: каждый шаг A.2–A.9 и зачем
- [ ] Feature selection: что убрали и почему; почему не отбор по Pearson (топ-5 MAE ≈ 161 000 $ против всех ≈ 126 000 $)
- [ ] Результат: MAE в долларах и интерпретация R² («модель объясняет …% вариации цены»); сравнить с примером из задания (MAE 167 365 $)
- [ ] Вставить три скриншота из B
- [ ] Отдать Claude на проверку цифр перед сдачей
