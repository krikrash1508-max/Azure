# Домашка занятия 10: King County, Linear Regression

Задание: `materials/Class10_Linear_regression_task_kc_house_data_description_and_task.docx`
Данные: `materials/Class10_Linear regression task_kc_house_data.csv`
Цель: как можно **меньше MAE** и как можно **больше R²**, R² проинтерпретировать.

Цифры ниже посчитаны в Python (16.12.2026) для проверки. Для отчёта берём цифры из Azure, они могут немного отличаться.

## 1. Что в датасете (для отчёта)

- **21 613 строк, 21 колонка**: 1 target (`price`) + 20 признаков.
- **Пропусков нет.** Полных дубликатов строк нет. 177 id повторяются: один дом продан дважды за период, это нормальные разные продажи.
- Период продаж: 02.05.2014 – 27.05.2015.

| Тип | Колонки |
|---|---|
| Идентификатор / дата (в модель не идут) | `id`, `date` |
| Числовые непрерывные | `price`, `sqft_living`, `sqft_lot`, `sqft_above`, `sqft_basement`, `sqft_living15`, `sqft_lot15`, `lat`, `long`, `yr_built`, `yr_renovated` |
| Числовые дискретные / порядковые | `bedrooms` (0–33), `bathrooms` (0–8), `floors` (1–3.5), `view` (0–4), `condition` (1–5), `grade` (1–13) |
| Бинарный | `waterfront` (0/1, только 163 дома у воды) |
| Категориальный (хоть и цифры!) | `zipcode`, 70 почтовых индексов |

**Target `price`:** min 75 000, max 7 700 000, M = 540 088, SD = 367 127, Md = 450 000. Сильная правая асимметрия (skewness 4.02): большинство домов дешёвые, немного очень дорогих.

**На что обратить внимание:**
- `bedrooms = 33` у дома 1 620 sqft с 1.75 ванной — явная ошибка ввода (скорее всего 3). Удаляем.
- `sqft_living = sqft_above + sqft_basement` **ровно в 100% строк**. Значит, `sqft_above` и `sqft_basement` не добавляют информации и дублируют `sqft_living` (мультиколлинеарность). Оставляем только `sqft_living`.
- `yr_renovated = 0` значит «не ремонтировался» (так у 20 699 домов), это не год 0.
- `zipcode` записан цифрами, но это **категория**: индекс 98178 не «больше» индекса 98125. Его надо перевести в категорию.

## 2. Корреляция признаков с price (Pearson)

| Признак | r |
|---|---|
| sqft_living | .70 |
| grade | .67 |
| sqft_above | .61 |
| sqft_living15 | .59 |
| bathrooms | .53 |
| view | .40 |
| sqft_basement | .32 |
| bedrooms | .31 |
| lat | .31 |
| waterfront | .27 |
| floors | .26 |
| yr_renovated | .13 |
| sqft_lot | .09 |
| sqft_lot15 | .08 |
| yr_built | .05 |
| condition | .04 |
| long | .02 |

## 3. Какие варианты модели что дают (75/25, среднее по 5 случайным разбиениям)

| Вариант | MAE, $ | R² |
|---|---|---|
| Только топ-5 признаков по корреляции | 161 080 | .545 |
| Топ-8 по корреляции | 154 534 | .583 |
| Все 17 числовых | 126 297 | .693 |
| 15 числовых (без sqft_above/basement), выбросы удалены | 101 389 | .708 |
| **15 числовых + zipcode как категория, выбросы удалены** | **≈ 75 000** | **≈ .83** |

**Главные выводы:**
1. **Отбрасывать признаки по слабой корреляции здесь вредно.** Например, `yr_built` сам по себе почти не связан с ценой (r = .05), но при равной площади и качестве новый дом стоит иначе, чем старый. Pearson смотрит на каждый признак отдельно, а регрессия — на все вместе.
2. **`zipcode` даёт самый большой прирост**: MAE падает примерно на 25 000 $. Цена сильно зависит от района.
3. Удаление экстремальных выбросов в price и sqft_living снижает MAE ещё примерно на 25 000 $ (удаляем 421 строку = 1,9%, меньше лимита 5%).

## 4. Pipeline в Azure (по шагам)

Схема на холсте:
```
kc_house_data → Summarize Data #1
      ↓
Apply Math Operation (yr_built − 2026) → Select Columns → Edit Metadata → Clip Values #1 (price) → Clip Values #2 (sqft_living)
→ Clip Values #3 (bedrooms) → Clean Missing Data → Convert to Indicator Values → Summarize Data #2
      ↓
Split Data ─(левый выход 75%)→ Train Model ← Linear Regression
           └(правый выход 25%)→ Score Model ← Train Model
                                     ↓
                               Evaluate Model
```
После каждого модуля: правый клик → **Preview data** (или двойной клик → Outputs + logs) и сверить контрольную цифру.

### Шаг 0. Загрузка датасета
1. ml.azure.com → workspace → **Data** → **+ Create**. Name `kc_house_data`, Type **Tabular**.
2. **From local files** → `Class10_Linear regression task_kc_house_data.csv`.
3. Settings: **Delimited**, **Comma**, **Use headers from the first file**.
4. Schema: `id`, `date`, `zipcode` поставить **String**. Остальные должны быть числовыми (Integer/Decimal).
5. **Create** → Designer → новый pipeline (**classic prebuilt components**) → Settings: выбрать compute → перетащить `kc_house_data` на холст.
- ✅ Проверка: **21 613 rows, 21 columns**.

### Шаг 1. Summarize Data #1 (для Data exploration)
Вход: датасет. Настроек нет.
- Выписать в таблицу min, max, Mean, Median, **Sample Standard Deviation**, Missing Value Count, Unique Value Count, тип.
- ✅ price: Mean ≈ 540 088, SD ≈ 367 127, Median 450 000, Missing везде 0. bedrooms max = **33**.

### Шаг 2. Apply Math Operation — возраст дома (сделали на уроке)
Вход: датасет (тот же выход, что идёт в Summarize Data).
- Category **Operations**, Arithmetic operation **Subtract**
- Second argument type **Constant**, Second argument **2026**
- Output mode **Append** (yr_built остаётся, рядом появляется новая колонка)
- Column set: `yr_built`
- ✅ **22 колонки**. Новая колонка называется примерно `Subtract(yr_built_$2026)`, точное имя посмотреть в Preview data — оно нужно в шаге 3.
- ⚠️ Получается **yr_built − 2026**, то есть возраст дома **со знаком минус** (дом 1955 года → −71). Для модели это не важно, но в отчёте коэффициент читать наоборот: чем больше значение (ближе к 0), тем дом новее.
- Зачем: «возраст дома» понятнее как признак, чем «год постройки».
- Для модели линейной регрессии это **не меняет MAE и R²**: возраст — это тот же yr_built, сдвинутый на константу. Поэтому дальше оставляем только одну из двух колонок (см. шаг 3), иначе это полный дубль, как sqft_above + sqft_basement.

### Шаг 3. Select Columns in Dataset
Вход: Apply Math Operation (Result_dataset). Edit column → **Exclude** by name: `id`, `date`, `sqft_above`, `sqft_basement`, **`yr_built`**.
- ✅ **17 колонок** (вместо yr_built теперь колонка возраста).
- Зачем: id и date не свойства дома; sqft_above + sqft_basement = sqft_living ровно в каждой строке (дубль информации); yr_built после шага 2 дублирует колонку возраста.

### Шаг 4. Edit Metadata
Вход: Select Columns. Column: `zipcode`. Data type **String**, Categorical **Make categorical**, Fields **Unchanged**.
- Зачем: zipcode — номер района, а не число. Без этого Convert to Indicator Values его не возьмёт.

### Шаг 5. Clip Values #1 — выбросы price
Вход: Edit Metadata.
- Set of thresholds: **ClipPeaks**
- Threshold for peaks: **Constant**, Constant value for upper threshold: **1747936**
- Substitute value for peaks: **Missing**
- List of columns: `price`
- Overwrite flag ✓, Add indicator columns ✗
- Откуда число: M + 3.29·SD = 540 088 + 3.29 × 367 127. Нижний порог не нужен (M − 3.29·SD < 0).
- ✅ 326 значений станут пустыми.

### Шаг 6. Clip Values #2 — выбросы sqft_living
Как шаг 5, но upper **5102**, колонка `sqft_living` (2 080 + 3.29 × 918).
- ✅ 190 значений станут пустыми (многие в тех же строках, что и price).

### Шаг 7. Clip Values #3 — ошибка bedrooms
Как шаг 5, но upper **30**, колонка `bedrooms`. Убирает только дом с 33 спальнями.

### Шаг 8. Clean Missing Data
Вход: Clip Values #3. Columns: `price`, `sqft_living`, `bedrooms`. Min ratio **0**, Max ratio **1**. Cleaning mode **Remove entire row**.
- ✅ **21 192 строки** (удалена 421 строка = 1,9%).

### Шаг 9. Convert to Indicator Values
Вход: Clean Missing Data. Columns: `zipcode`. **Overwrite categorical columns ✓**.
- ✅ **86 колонок** (16 + 70 колонок `zipcode-98001` …).

### Шаг 10. Summarize Data #2 (по желанию)
Вход: Convert to Indicator Values. Чтобы в отчёте показать, как изменились price и sqft_living после удаления выбросов.

### Шаг 11. Split Data
Вход: Convert to Indicator Values.
- Splitting mode **Split Rows**, Fraction of rows in first output **0.75**, Randomized split ✓, **Random seed** (любое число, например 123 — записать), Stratified split **False**.
- ✅ левый выход ≈ 15 894 строки (train), правый ≈ 5 298 (test).
- 📸 скриншот свойств Split Data.

### Шаг 12. Linear Regression + Train Model
- **Linear Regression**: настройки по умолчанию (Ordinary Least Squares, Include intercept ✓).
- **Train Model**: левый вход ← Linear Regression, правый вход ← **левый** выход Split Data. Label column: `price`.

### Шаг 13. Score Model
Левый вход ← Train Model, правый вход ← **правый** выход Split Data.
- ✅ в Preview появилась колонка **Scored Labels** (предсказанная цена) рядом с `price`.

### Шаг 14. Evaluate Model
Левый вход ← Score Model.

### Запуск
**Submit** (Configure & Submit) → новый experiment, например `kc-house-linreg` → ждать, пока все модули станут зелёными.
- Результат: Evaluate Model → Preview data / Outputs + logs → **Evaluation results**.
- ✅ ожидаемо: MAE ≈ 75 000 $, RMSE ≈ 108 000 $, R² ≈ .83 (точные цифры зависят от seed).
- 📸 скриншот Evaluation results и скриншот всего pipeline.

### Если результат хуже ожидаемого
- MAE ≈ 100 000 $, R² ≈ .71 → zipcode не превратился в 70 колонок (проверить шаги 4 и 9).
- Строк не 21 192 → проверить пороги в Clip Values и Substitute value = **Missing**.
- Модуль красный → двойной клик → Outputs + logs → `std_log.txt`, прислать мне текст ошибки.

**Почему пороги выбросов в долларах, а не через Normalize:** если нормализовать `price` (z-score), Azure покажет MAE в единицах SD, а не в долларах, и его нельзя будет сравнить с примером из задания. Поэтому порог ±3.29 SD считаем заранее и задаём числом в исходных единицах.

Для сравнения: в примере из задания MAE = 167 365 $.

## 4a. Результат в Azure (17.12.2026, всё зелёное)

Контрольные цифры совпали с планом: после Select Columns 17 колонок, после Clean Missing Data 21 192 строки.

| Метрика (Evaluate Model) | Значение |
|---|---|
| Mean Absolute Error | 75 057.80 $ |
| Root Mean Squared Error | 107 616.64 $ |
| Relative Squared Error | 0.166 |
| Relative Absolute Error | 0.376 |
| Coefficient of Determination (R²) | 0.834 |

Сравнение с примером из задания: MAE 167 365 $ → 75 058 $, то есть ошибка меньше в 2,2 раза.

Как читать (для интерпретации; текст в отчёте пишем своими словами):
- **MAE**: в среднем предсказанная цена отличается от настоящей на ≈ 75 000 $, это ≈ 14% от средней цены (≈ 540 000 $).
- **RMSE > MAE** (107 617 против 75 058): RMSE сильнее наказывает большие ошибки. Разница говорит, что есть отдельные дома с крупными промахами, скорее всего дорогие.
- **R² = 0.834**: модель объясняет ≈ 83% вариации цены на тестовой выборке; 17% остаются необъяснёнными (то, чего нет в данных: ремонт внутри, состояние рынка и т.п.).
- **RSE = 1 − R²** (0.166): квадратичная ошибка модели составляет 16,6% от ошибки «наивной» модели, которая всегда предсказывает среднюю цену.
- **RAE = 0.376**: абсолютная ошибка модели составляет 37,6% от абсолютной ошибки той же «наивной» модели.

### Почему нет Normalize Data, bins и Filter Based Feature Selection (одной-двумя фразами в отчёт)
- **Normalize Data**: у Linear Regression (OLS) масштаб признаков не меняет предсказания, MAE и R²; поменялись бы только коэффициенты. Нормализовать `price` нельзя: MAE получился бы в единицах SD и его нельзя было бы сравнить с примером из задания (167 365 $). Выбросы уже убраны через Clip Values и Clean Missing Data. Курс советует нормализовать только там, где это нужно (сл. 62–63).
- **Group Data into Bins**: превращает число в группу и теряет информацию. Линейной регрессии нужны точные `sqft_living`, `grade` и т.п., а не их интервалы.
- **Filter Based Feature Selection (Pearson)**: проверено в разделе 3, отбор по корреляции ухудшает модель (топ-8: MAE 154 534 $ против ≈ 75 000 $ со всеми признаками). Поэтому убрали только бессмысленные и дублирующие колонки.
- **Score Model: 87 колонок** = 86 после Convert to Indicator Values + `Scored Labels`. **5 298 строк** = тестовые 25%.

### Колонка Scored Labels (Score Model, тест 5 298 строк): what it does and how it behaves
**Что это:** предсказанная моделью цена дома в $ для каждой тестовой строки. Модель эти дома не видела, поэтому сравнение `Scored Labels` с настоящей `price` показывает, как модель работает на новых данных. Из этих двух колонок Evaluate Model и считает MAE, RMSE и R².

| | `price` (настоящая) | `Scored Labels` (предсказание) |
|---|---|---|
| Mean | 508 824 | 510 294 |
| Median | 449 000 | 482 912 |
| SD | 264 151 | 240 899 |
| Min | 75 000 | **−128 799** |
| Max | 1 740 000 | 1 452 879 |

**Как себя ведёт:**
1. **Средние почти равны** (разница ≈ 1 500 $, 0,3%): систематически модель не завышает и не занижает.
2. **Предсказания «сжаты» к среднему**: SD меньше, max ниже (1,45 млн против 1,74 млн), median выше. Дорогие дома модель недооценивает (775 000 → 571 424), дешёвые переоценивает. Это типично для регрессии и объясняет, почему RMSE (107 617) заметно больше MAE (75 058): крупные промахи приходятся на дорогие дома.
3. **Есть отрицательные предсказания** (min −128 799 $). Цена не бывает отрицательной; линейная модель просто продлевает прямую и ничем не ограничена. Это ограничение модели для отчёта. Возможное улучшение: предсказывать log(price).
4. Распределение предсказаний, как и `price`, скошено вправо, но хвост короче.

## 5. Что сдать (по заданию)

- [ ] Data exploration: число признаков и строк, типы, распределения, надёжность (пропусков нет, ошибка bedrooms = 33)
- [ ] Data preparation: каждое действие и зачем (разделы 1 и 4 выше)
- [ ] Feature selection: метод и какие признаки оставили. У нас: оставили все осмысленные признаки, убрали id, date (не признаки дома) и sqft_above/sqft_basement (дублируют sqft_living); yr_built заменили возрастом дома (Apply Math Operation)
- [x] Скриншот всего pipeline
- [x] Скриншот визуализации Evaluate Model
- [x] Скриншот свойств Split Data (Split Rows, 0.75, Randomized True, seed **123**, Stratified False; train 15 894 / test 5 298)
- [ ] Колонка **Scored Labels** (предсказанная цена) из Score Model: что она значит и как себя ведёт (диапазон, сравнение с настоящей `price`, на каких домах модель ошибается сильнее всего, например на дорогих)
- [ ] Интерпретация: «R² = .83: модель объясняет 83% вариации цены домов на тестовой выборке; в среднем ошибается на ≈ 75 000 $» — написать своими словами по цифрам из Azure
