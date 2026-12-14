# 05. Edit Metadata #1: исправляем типы

## Что делаем
Меняем тип колонок **Status, Sex, Edema** со String на **Categorical**.

## Как (в Azure)
1. Модуль **Edit Metadata** → вход: Cleaned dataset из шага 04.
2. **Column** → Edit column → by name: `Status`, `Sex`, `Edema`.
3. Data type: **Unchanged**.
4. **Categorical: Make categorical**.
5. Fields: Unchanged. New column names: пусто.

## Что изменилось
| Колонка | Было | Стало | Категории |
|---|---|---|---|
| Status | String | **Categorical** | C, CL, D |
| Sex | String | **Categorical** | F, M |
| Edema | String | **Categorical** | N, S, Y |

Строк 412, колонок 14: меняется только тип, данные те же.

**Stage оставляем числовым.** Это порядковая шкала (1 < 2 < 3 < 4): чем выше стадия, тем тяжелее болезнь. В числовом виде модель видит этот порядок. На уроке так же сделали с num-of-cylinders (string → numeric, сл. 57–58).

## Зачем
- Azure не знает шкал измерения: текст он считает **String**, то есть просто текстом (сл. 16–17). Статус пациента, пол и отёки — это **номинальные** переменные с несколькими категориями, поэтому правильный тип для них Categorical (сл. 38, 60–61).
- **Convert to Indicator Values** (шаг 06) работает только с categorical-колонками. Без этого шага он выдаст ошибку.
- Модели и Chi-squared тоже правильно обрабатывают категориальные признаки, только если у них тип Categorical.

## Для отчёта
По шаблону сл. 41: какие типы были неверные и во что их перевели (String → Categorical для Status, Sex, Edema; Stage оставили numeric как порядковую шкалу).
