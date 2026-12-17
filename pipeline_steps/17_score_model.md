# 17. Score Model (×2): предсказания на test

## Что делаем
Применяем каждую обученную модель к **test-части** (120 пациентов) и получаем предсказание для каждого.

## Как (в Azure)
1. **Score Model #1**: левый вход ← Train Model #1 (Logistic Regression), правый вход ← **правый** выход Split Data (test).
2. **Score Model #2**: левый вход ← Train Model #2 (Boosted Decision Tree), правый вход ← тот же правый выход Split Data.

## Что изменилось
К test-таблице добавляются **2 колонки**: 120 × 11.
- **Scored Labels** — предсказанный класс: 1 (умрёт) или 0 (жив).
- **Scored Probabilities** — вероятность класса 1, от 0 до 1.
- Связь: **Scored Labels = 1, если Scored Probabilities ≥ 0.5**, иначе 0.

## Зачем
Evaluate Model сравнивает Scored Labels / Scored Probabilities с настоящим `Died` и считает метрики.

## Что посмотреть (для отчёта, как в King County)
Открыть выход Score Model #1 → Visualize:
- Колонку **Scored Probabilities**: распределение (много значений около 0 и около 1 = модель «уверена»).
- Найти несколько строк, где `Died` = 1, а Scored Labels = 0: это **пропущенные смерти** (False Negative), самая опасная ошибка в медицине.
- Количество 1 в Scored Labels (≈ 44 в Python) сравнить с количеством 1 в `Died` (≈ 44).

## Для отчёта
Что такое Scored Labels и Scored Probabilities и как они связаны (порог 0.5); описать, как ведёт себя колонка.
