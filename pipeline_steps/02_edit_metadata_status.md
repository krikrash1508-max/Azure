# 02. Edit Metadata #1: Status → Categorical

## Что делаем
Меняем тип колонки **Status** со String на **Categorical**. На холсте это первый модуль `edit_metadata` после датасета.

## Как (в Azure)
1. Модуль **Edit Metadata** → вход: датасет `cirrhosis` (тот же выход, что идёт в Summarize Data).
2. **Column** → Edit column → by name: `Status`.
3. Data type: **Unchanged**.
4. **Categorical: Make categorical**.
5. Fields: Unchanged. New column names: пусто.

## Что изменилось
| Колонка | Было | Стало | Категории |
|---|---|---|---|
| Status | String | **Categorical** | C (232), CL (25), D (161) |

Строк 418, колонок 20: меняется только тип, данные те же.

## Зачем
- **Convert to Indicator Values** (шаг 03) работает только с categorical-колонками. Без этого шага он выдаст ошибку. Поэтому Status переводим сразу, в самом начале.
- Azure не знает шкал измерения: текст он считает **String**, то есть просто текстом (сл. 16–17). Статус пациента — **номинальная** переменная с тремя категориями, правильный тип для неё Categorical (сл. 38, 60–61).
- Sex и Edema тоже должны стать categorical. Это делаем позже, отдельным модулем (шаг 07): для Convert to Indicator Values они не нужны.

## Для отчёта
По шаблону сл. 41: Status переведён из String в Categorical, чтобы сделать dummy coding.
