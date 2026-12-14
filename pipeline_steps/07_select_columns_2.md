# 07. Select Columns in Dataset #2: убираем Status-C и Status-CL

## Что делаем
Оставляем только **Status-D** как будущий target, а **Status-C** и **Status-CL** убираем.

## Как (в Azure)
1. Модуль **Select Columns in Dataset** → вход: выход шага 06.
2. Edit column → **With rules**: Begin with **All columns** → **Exclude** → column names `Status-C`, `Status-CL` (названия как в Preview data шага 06).

## Что изменилось
| | До | После |
|---|---|---|
| Строк | 412 | 412 |
| Колонок | 16 | **14** |

## Зачем
- Status-C и Status-CL — это **тот же target**, только в другой записи. Если их оставить, модель «узнает» ответ: если Status-C = 0 и Status-CL = 0, то пациент умер. Это **утечка информации о target (data leakage)**, модель была бы идеальной на бумаге и бесполезной в жизни.
- Кроме того, три колонки всегда дают в сумме 1, то есть одна полностью определяется двумя другими (dummy variable trap).

## Для отчёта
Достаточно одной фразы в Select Columns: Status-C и Status-CL удалены, потому что они дублируют target.
