# 07. Edit Metadata #2: Sex и Edema → Categorical

## Что делаем
Меняем тип колонок **Sex** и **Edema** со String на **Categorical**. На холсте это `edit_metadata_1`.

## Как (в Azure)
1. Модуль **Edit Metadata** → вход: Cleaned dataset из шага 06.
2. **Column** → Edit column → by name: `Sex`, `Edema`.
3. Data type: **Unchanged**.
4. **Categorical: Make categorical**.
5. Fields: Unchanged. New column names: пусто.

## Что изменилось
| Колонка | Было | Стало | Категории |
|---|---|---|---|
| Sex | String | **Categorical** | F, M |
| Edema | String | **Categorical** | N, S, Y |

Строк 412, колонок 14: меняется только тип, данные те же.

**Stage оставляем числовым.** Это порядковая шкала (1 < 2 < 3 < 4): чем выше стадия, тем тяжелее болезнь. В числовом виде модель видит этот порядок. На уроке так же сделали с num-of-cylinders (string → numeric, сл. 57–58).

## Зачем
- Azure не знает шкал измерения: текст он считает **String**, то есть просто текстом (сл. 16–17). Пол и отёки — **номинальные** переменные, правильный тип для них Categorical (сл. 38, 60–61).
- Модели и Chi-squared (шаг 13) правильно обрабатывают категориальные признаки, только если у них тип Categorical.
- Status уже переведён раньше (шаг 02), потому что он нужен для Convert to Indicator Values.

## Для отчёта
По шаблону сл. 41: какие типы были неверные и во что их перевели (String → Categorical: Status в шаге 02, Sex и Edema здесь; Stage оставили numeric как порядковую шкалу).
