# 06. Clean Missing Data #2: удаляем строки без Stage

## Что делаем
Удаляем строки, где пропущен **Stage** (стадия болезни, 1–4). На холсте это `clean_missing_data_1` (второй из двух).

## Как (в Azure)
1. Модуль **Clean Missing Data** → вход: левый выход шага 05 (Cleaned dataset).
2. **Columns to be cleaned** → Edit column → by name → `Stage`.
3. Minimum missing value ratio: **0**; Maximum missing value ratio: **1**.
4. **Cleaning mode: Remove entire row**.
5. Дальше используем левый выход **Cleaned dataset**.

## Что изменилось
| | До | После |
|---|---|---|
| Строк | 418 | **412** |
| Колонок | 14 | 14 |
| Пропусков в Stage | 6 | 0 |
| Пропусков во всём датасете | 6 | **0** |

Удалённые 6 строк: 4 умерших (Status-D = 1) и 2 живых (все из группы без испытания).

## Зачем
- Stage — **категориальный по смыслу** (порядковая шкала 1–4). Среднее или медиану для категорий ставить нельзя (сл. 52): стадия «3.02» не существует.
- Можно было бы поставить моду (3), но 6 строк — это всего **1,4%**, удалить проще и честнее, чем придумывать стадию.

## Для отчёта
По шаблону сл. 55: «six cases were removed from the dataset due to missing values in feature Stage. As a result, we have 412 rows». Удалено 1,4% строк, лимит 10% соблюдён.
