# 17. Score Model (×2): предсказания на test

## Что делаем
Применяем каждую обученную модель к **test-части** (100 пациентов) и получаем предсказание для каждого.

## Как (в Azure)
Слева **Model Scoring & Evaluation → Score Model**. Ставим **два**. У Score Model **два входа** сверху и **один выход** снизу.

| Модуль | Левый вход (Trained model) | Правый вход (Dataset) |
|---|---|---|
| **Score Model #1** | выход Train Model #1 (Logistic Regression) | **правый** выход Split Data (test) |
| **Score Model #2** | выход Train Model #2 (Boosted Decision Tree) | **правый** выход Split Data (test) |

Настроек нет (Append score columns to output: ✓ по умолчанию).
Выход (Scored dataset): Score Model #1 → **левый** вход Evaluate Model, Score Model #2 → **правый** вход Evaluate Model (шаг 18).

## Что изменилось
К test-таблице добавляются **2 колонки**: 100 × 11.
- **Scored Labels** — предсказанный класс: 1 (умрёт) или 0 (жив).
- **Scored Probabilities** — вероятность класса 1, от 0 до 1.
- Связь: **Scored Labels = 1, если Scored Probabilities ≥ 0.5**, иначе 0.

## Зачем
Evaluate Model сравнивает Scored Labels / Scored Probabilities с настоящим `Died` и считает метрики.

## Что посмотреть (для отчёта, как в King County)
Открыть выход Score Model #1 → Visualize:
- Колонку **Scored Probabilities**: распределение (много значений около 0 и около 1 = модель «уверена»).
- Найти несколько строк, где `Died` = 1, а Scored Labels = 0: это **пропущенные смерти** (False Negative), самая опасная ошибка в медицине.
- Количество 1 в Scored Labels (≈ 39 в Python) сравнить с количеством 1 в `Died` (≈ 37).

## Для отчёта
Что такое Scored Labels и Scored Probabilities и как они связаны (порог 0.5); описать, как ведёт себя колонка.
