# 08. Edit Metadata #3: Status-D → Died (target)

## Что делаем
Переименовываем **Status-D** в **Died** и делаем колонку **categorical**. На холсте это `edit_metadata_2`.

## Как (в Azure)
1. Модуль **Edit Metadata** → вход: выход шага 07 (Edit Metadata #2).
2. Column → by name: `Status-D`.
3. Data type: Unchanged. **Categorical: Make categorical**. Fields: Unchanged.
4. **New column names: `Died`**.

## Что изменилось
| | До | После |
|---|---|---|
| Строк / колонок | 412 / 14 | 412 / 14 |
| Название | Status-D | **Died** |
| Тип | numeric (0/1) | **categorical** (0/1) |

Распределение target: **Died = 1: 157 (38,1%)**, Died = 0: 255 (61,9%).
Классы не идеально сбалансированы, но и не сильно (примерно 40/60). На этапе модели смотреть не только на Accuracy, но и на Precision, Recall, F1, AUC.

Колонки теперь: Age, Sex, Edema, Bilirubin, Cholesterol, Albumin, Copper, Alk_Phos, SGOT, Tryglicerides, Platelets, Prothrombin, Stage, **Died**.

## Зачем
- Понятное имя: в отчёте и в настройках модели сразу видно, что предсказываем (сл. 59: переименование через Edit Metadata).
- Categorical: target — это **класс** (умер / жив), а не число. Так Azure правильно считает Chi-squared в шаге 13, а Two-Class модели видят две категории.

## Для отчёта
Target `Died`: 1 = died, 0 = alive. Распределение 157 / 255 (38% / 62%).
