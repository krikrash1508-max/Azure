# План проекта — Introduction to Online Analysis and Data Mining

Преподаватель: Jacek Mańko · Kozminski University

## Сроки

| Дата | Что | Примечание |
|---|---|---|
| **20.01 / 21.01.2027** | Промежуточная консультация | Обязательна, без оценки. Показываем текущий прогресс, без презентации |
| **27.01 / 28.01.2027** | Финальный тест (40% оценки) | Индивидуально |
| **05.02.2027 (пт)** | Сдача отчёта (60% оценки) | На jmanko@kozminski.edu.pl, в копии все участники группы |

## Суть задания

ML-проект в **Azure ML Designer** (ml.azure.com), **регрессия или классификация**, по всем этапам CRISP-DM.
Отчёт на 10–15 страниц плюс скриншот всего пайплайна на одну страницу, **все модули с зелёными галочками**.

### Требования к датасету
- Минимум **100 строк и 5 колонок**, желательно **не больше 30 колонок**
- Источник: Kaggle, UCI и т.п.
- **Нельзя**: Iris, Titanic, Automobile и любые другие датасеты, которые разбирали на занятиях
- Избегать рейтинговых данных и датасетов с большим количеством текста

### Что оценивается
1. Соблюдение дедлайна
2. Тщательный разбор данных и предобработка: никаких оставшихся пропусков, сильных выбросов и неправильных типов
3. Пайплайн выполняется без ошибок, только зелёные галочки
4. Сами значения метрик **не оцениваются**. Оценивается умение **объяснить**, что они значат и почему они хорошие или плохие
5. Обоснование каждого решения: что сделали, как и почему. Методология важнее результата

### Правила использования AI
Нельзя бездумно копировать текст, созданный AI. **Сгенерированные ссылки на литературу считаются плагиатом.**
→ Я помогаю с анализом, логикой и пайплайном в Azure. Текст отчёта пишешь своими словами, литературу ищешь и проверяешь сама.

## Структура отчёта (≈ объём)

| Раздел | Страниц | Содержание |
|---|---|---|
| Introduction & literature review | 2–3 (вместе с методологией) | Почему эта тема, важность, пробелы в исследованиях, мотивация |
| Methodology | ↑ | Бизнес- или научная цель, гипотезы, инструменты, источник данных |
| Data understanding | 3–4 | Описание, визуализации, качество, надёжность, target и features |
| Data preparation + feature selection | 3–4 | Все шаги, сколько строк и колонок удалено, выбор признаков в Azure |
| Modelling & evaluation | ~2 | Алгоритм и обоснование, split, score, метрики с интерпретацией |
| Conclusion & outcomes | 1–2 | Выводы, следующие шаги, применение |
| References | — | Только реальные проверенные источники |

## Датасет

**Cirrhosis Patient Survival Prediction** — https://archive.ics.uci.edu/dataset/878/cirrhosis+patient+survival+prediction+dataset-1

- 418 пациентов × 17 признаков, есть пропуски (NA)
- Источник: исследование первичного билиарного цирроза в Mayo Clinic, 1974–1984
- Target: `Status` — D (умер), C (цензурирован, жив), CL (жив благодаря трансплантации печени)
- Задача: **бинарная классификация** (решено 14.12.2026): новый target `Died` = 1, если `Status` = D, иначе 0 (C и CL = «жив»)
  - Почему не 3 класса: CL очень мало (~25 из 418, ~6%, после удаления пропусков ещё меньше), модель почти не будет его предсказывать; CL по смыслу = жив на момент трансплантации; Two-Class даёт вероятность 0–1, ROC и AUC (занятие 9)
  - Обоснование объединения C + CL записать в отчёт
- Перед использованием прочитать исходную статью на странице UCI (Dickson et al., 1989) и проверить её самостоятельно

## Пайплайн в Azure (по образцу занятий 7–8)

### 1. Data understanding (чек-лист со слайда 51)
- [ ] Источник данных: кто, когда и зачем собрал, использовался ли в исследованиях, ограничения и смещения
- [ ] Стабильность данных: high ≥ 1 год / medium ~6 мес. / low 1–3 мес.
- [ ] Число строк и признаков, типы (string / categorical / numeric)
- [ ] Модуль **Summarize Data**: для числовых min, max, mean, SD, median; для категориальных число категорий, метки, мода
- [ ] Skewness и kurtosis с интерпретацией, гистограммы
- [ ] Пропуски и надёжность (reliability = 1 − доля пропусков)
- [ ] Потенциальные выбросы, аномалии и ошибки
- [ ] (доп.) связи между переменными

### 2. Data preparation (модули Azure)
- [ ] **Пропуски (решено 14.12.2026, см. «Что важно для проекта»):**
  - [ ] **Select Columns in Dataset**: удалить колонки Drug, Ascites, Hepatomegaly, Spiders (по 106 пропусков, 25%)
  - [ ] **Clean Missing Data** → *Replace with median*: Cholesterol, Tryglicerides, Copper, Alk_Phos, SGOT, Platelets, Prothrombin
  - [ ] **Clean Missing Data** → *Remove entire row*: Stage (6 строк) → 412 строк
- [ ] **Edit Metadata**: string → categorical, правильные типы, переименование
- [ ] **Normalize Data** (Z-score) для 8 признаков с выбросами (без Age и Platelets), затем выбросы ±3.29: в Bilirubin, Albumin, Prothrombin **удалить строки** (Clip Values → Missing + Clean Missing Data), в остальных 5 → **Threshold** (решено 14.12.2026, см. «Что важно для проекта»)
- [x] (по необходимости) **Convert to Indicator Values** (dummy coding) → используем для target (шаг 03)
- [x] **Group Data into Bins: не делаем** (решено 14.12.2026, см. «Что важно для проекта»)
- [ ] **Target через dummy coding** (решено 14.12.2026, только модули с урока): Edit Metadata (`Status` → categorical) → **Convert to Indicator Values** (`Status` → `Status-C`, `Status-CL`, `Status-D`) → Select Columns оставляет `Status-D` = target (1 = умер, 0 = C/CL) → в конце Edit Metadata: переименовать в `Died`, categorical
- [ ] **Select Columns in Dataset**, оставить нужные колонки; убрать `Status`, `ID` и `N_Days` (утечка информации о target)
- [ ] Записать, сколько строк и колонок осталось после каждого шага

### 3. Feature selection
- [ ] **Filter Based Feature Selection**: Pearson для числового target (регрессия) или другой метод для категориального target (например, Chi-squared или Mutual Information). У нас target `Died`
- [ ] Интерпретировать коэффициенты, выбрать топ-N признаков, указать итоговый размер датасета

### 4. Modelling & evaluation
- [x] **Split Data** 0.75, stratified по `Died` (решено 17.12.2026, как на занятии)
- [x] Алгоритм: **Two-Class Logistic Regression** / **Two-Class Boosted Decision Tree** (target `Died`)
- [x] **Train Model** → **Score Model** → **Evaluate Model**
- [x] Метрики. Регрессия: MAE, RMSE, R². Классификация: Accuracy, Precision, Recall, F1, AUC, confusion matrix
- [x] Интерпретация: подтвердилась ли гипотеза, есть ли бизнес-ценность
- [ ] Теория ML для обоснования (занятие 9, `materials/text/DATA MINING 9.txt`): supervised → classification; критерии выбора алгоритма (accuracy, training time, linearity, parameters, features); overfitting = сравнение train vs test; модель выдаёт вероятность 0–1. Подробно — в [REPORT_CHECKLIST.md](REPORT_CHECKLIST.md), раздел 6
- [ ] Занятие 10 (17.12.2026, `materials/text/DATA MINING 10.txt`) — **Linear Regression**, это регрессия, а не наша классификация. Что берём для проекта:
  - цепочку Split Data → Train Model → Score Model → Evaluate Model (она одинакова для регрессии и классификации; меняются только модуль алгоритма и метрики в Evaluate)
  - на занятии Split **75/25** — взяли так же (17.12.2026); Random seed фиксирует случайное разбиение (сл. 24)
  - для отчёта: критерии выбора алгоритма (сл. 8), зачем train/test — overfitting (сл. 22–23)
  - не берём: Linear Regression и метрики MAE/RMSE/R² — target `Died` категориальный
  - домашнее задание занятия 10 (King County, цены домов, `materials/Class10_*`) — отдельная задача со своим отчётом, к проекту не относится. План: [homework_kc/README.md](homework_kc/README.md)

### 5. Скриншот всего пайплайна (все галочки зелёные) → в отчёт
Требование курса (Course Requirements, п. 4): один полностраничный скриншот как доказательство, что пайплайн выполняется без ошибок.

## Обязательные пункты отчёта: шаблоны REPORT из занятий 7–8

> Итоговый чек-лист всего отчёта по разделам: [REPORT_CHECKLIST.md](REPORT_CHECKLIST.md)

Сверено с `materials/text/DATA MINING 7&8.txt`. В скобках номер слайда и пример из урока (Automobile) — по нему видно, какого уровня детализации ждут.

| # | Пункт | Что написать | Пример с урока |
|---|---|---|---|
| 1 | Источник и стабильность (сл. 51) | Источник, когда и как собраны данные; стабильность high ≥ 1 год / medium ~6 мес. / low 1–3 мес. | UCI, 1985 Ward's Automotive Yearbook |
| 2 | Размер и типы (сл. 18) | Число строк и признаков; сколько числовых, string, categorical; целевая переменная | 205 строк, 26 признаков: 16 numeric, 10 string; target `price` |
| 3 | Описательная статистика (сл. 31–32, 42) | Числовые: min, max, M, SD, Md. Категориальные: число категорий, метки, (доп.) мода. Результат Summarize Data **не скриншотить, а выписать** текстом или своей таблицей (заметка с урока). SD брать из колонки **Sample Standard Deviation**, а не из *Mean Deviation* — это разные показатели | Price 5118–45400, M = 13207.13, SD = 7947.07, Md = 10295; fuel-type: 2 категории, чаще gas; make: чаще toyota |
| 4 | Выводы по визуализациям (сл. 41) | В каких переменных выбросы, какие распределения несимметричны; какие типы неверные и во что их перевести | string → categorical; num-of-cylinders → numeric |
| 5 | Распределения (сл. 48–49) | Skewness и kurtosis с интерпретацией + гистограммы. Exploratory: все числовые; hypothesis-driven: выбранные | Price SKE = 1.8 (right-skewed), K = 3.23 (leptokurtic) |
| 6 | Пропуски и reliability (сл. 34–35) | В скольких колонках пропуски; reliability = 1 − доля пропусков; диапазон и самая низкая | 7 колонок; .8–1 (высокая); минимум normalized-losses = .8 |
| 7 | Обработка пропусков (сл. 52–55) | Чем заменили числовые; что удалили для категориальных; сколько строк осталось | числовые → mean; 2 строки удалены из-за num-of-doors → 203 строки |
| 8 | Выбросы (сл. 67, 73, 76) | Z-score, порог ±3.29 SD → Clip Values в missing → удаление строк; сколько строк осталось | price и horsepower; 205 → 198 строк |
| 9 | Data preparation (сл. 82) | Перечислить ВСЕ операции: импутация, выбросы, нормализация, string/categorical → numeric, string → categorical, группировка категорий, bins, dummy coding | — |
| 10 | Feature selection (сл. 87, 93–94) | Метод, отобранные признаки с коэффициентами, итоговый размер датасета | Pearson, топ-6 (r = .84–.66) + target = 7 колонок |
| 11 | (доп.) Связи между переменными (сл. 51) | Визуализации связей признаков | — |
| 12 | Скриншот пайплайна (Course Req. п. 4) | Полностраничный, все модули с зелёными галочками | — |

### Что важно для нашего проекта (Cirrhosis)
- **Target бинарный:** `Died` (D против C/CL), см. раздел «Датасет».
- **Pearson не подходит:** target `Died` категориальный, а слайд 93 требует для этого случая другой метод. В Filter Based Feature Selection берём **Chi-squared** или **Mutual Information**.
- **Анализ exploratory:** выбросы проверяем во **всех** числовых переменных, а не в двух, как в примере (сл. 76).
- **Нормализуем выборочно:** не всё подряд, а только где есть сильные выбросы (сл. 62–63).
- **Пропуски в `cirrhosis.csv` (zip с UCI) записаны как `NA`** (проверено 14.12.2026): Cholesterol 134, Tryglicerides 136, Copper 108, Drug/Ascites/Hepatomegaly/Spiders/Alk_Phos/SGOT 106, Platelets 11, Stage 6, Prothrombin 2. После загрузки проверить в Summarize Data, что Azure считает их пропусками, а колонки числовыми. (Прямая ссылка data.csv на UCI — другая версия, там `NaN`/`NaNN`; её не используем.)
- **Пропуски: решение (14.12.2026).** Ограничение курса (со слов преподавателя, уточнить): удалять **не больше 10% строк**, поэтому 106 строк (25%) не удаляем. По слайду 52 (занятие 7–8): если в категориальной колонке много пропусков, удаляют колонку, а не строки; числовые заменяют (слайд 53).
  - **Drug, Ascites, Hepatomegaly, Spiders** (категориальные, по 106 пропусков, reliability ≈ .75) → удалить колонки
  - **Cholesterol (134), Tryglicerides (136), Copper (108), Alk_Phos (106), SGOT (106), Platelets (11), Prothrombin (2)** → заменить **медианой**: у этих признаков правосторонняя асимметрия, медиана устойчива к выбросам (занятие 4). Проверить skewness в Summarize Data
  - **Stage (6)** → удалить строки → **412 строк** (удалено 1,4%)
  - В отчёте: Drug удалить не жалко (в исходном исследовании препарат не повлиял на выживаемость); потеря Ascites — ограничение (клинически важный признак); у Cholesterol и Tryglicerides reliability ≈ .67–.68, треть значений — медиана (альтернатива: удалить и эти колонки)
- **Лимит 5–10% (со слов преподавателя) — на всё вместе:** пропуски + выбросы (±3.29 SD). Для сравнения, на уроке: 205 → 203 (пропуски) → 198 (выбросы), удалено 7 = 3,4%.
- **Выбросы: решение (14.12.2026), hypothesis-driven (сл. 48, 76).** Удаление во всех признаках убрало бы 47 строк (вместе со Stage 53 = 12,7% > лимита). Поэтому: в числовых признаках гипотезы (Bilirubin, Albumin, Prothrombin) выбросы **удаляем** → 12 строк, итого 418 → **400** (4,3%); в Cholesterol, Copper, Alk_Phos, SGOT, Tryglicerides **Clip → Threshold** (37 значений). Подробно: [pipeline_steps/10_remove_outliers_hypothesis.md](pipeline_steps/10_remove_outliers_hypothesis.md), [11_clip_values_threshold.md](pipeline_steps/11_clip_values_threshold.md)
- **Bins: решение (14.12.2026) — не делаем.** На уроке это дополнительный шаг (сл. 77, 82), в требованиях «if applicable». Почему: модели (Logistic Regression, Boosted Decision Tree) работают с непрерывными признаками, а разбиение на группы теряет информацию; дерево само находит границы разбиения; выбросы уже обработаны; Stage уже порядковая шкала 1–4. В отчёте написать одной фразой, что discretization рассматривали и сознательно не применяли. Bins для Age (возрастные группы) можно сделать только для иллюстрации в Data understanding, не для модели
- **Гипотеза (черновик, 14.12.2026):** по Dickson et al. (1989) смерть пациента связана с Age, Bilirubin, Albumin, Prothrombin, Edema. Проверка: попадут ли они в топ Filter Based Feature Selection и в важные признаки модели. Источник прочитать самостоятельно
- **Весь пайплайн по шагам** (что, как, что изменилось, зачем): папка [pipeline_steps/](pipeline_steps/README.md). Цифры посчитаны заранее в Python: [analysis/pipeline_check.py](analysis/pipeline_check.py)

## Этапы работы

- [x] Репозиторий GitHub подключён
- [x] Шаг 1. Выбрать тему и датасет → **Cirrhosis Patient Survival Prediction (UCI)**
- [x] Шаг 2. Цель, гипотеза и target: target `Died`, гипотеза Mayo Clinic (Age, Bilirubin, Albumin, Prothrombin, Edema). Текст написан в отчёте
- [x] Шаг 3. Настроить Azure: Azure for Students, workspace, compute cluster
- [x] Шаг 4. Загрузить датасет, data understanding (Summarize Data, шаг 01)
- [x] Шаг 5. Data preparation + feature selection (14.12.2026): 418 → 400 строк, Chi-squared top-8 → 400 × 9. Шаги 00–13 в [pipeline_steps/](pipeline_steps/README.md)
- [x] Шаг 6. Модель + оценка (17.12.2026), шаги 14–18:
  - Split Data **0.75** (как на занятии), stratified по `Died`, seed 123 → train 300, test 100 (37 умерших)
  - Two-Class Logistic Regression и Two-Class Boosted Decision Tree, по умолчанию; Train ×2, Score ×2, один Evaluate
  - Azure: **LR** Accuracy 0.770, Precision 0.694, Recall 0.676, F1 0.685, **AUC 0.816** (TP 25, FN 12, FP 11, TN 52); **BDT** 0.700 / 0.581 / 0.676 / 0.625 / AUC 0.809 (FP 18)
  - Выбрана **Logistic Regression**; порог **0.4** лучше 0.5: Accuracy 0.78, F1 0.732, Recall 0.811 (30 из 37 умерших). Порог выбран по test, это оговорка в отчёте
  - Скриншоты в [screenshots/](screenshots/): весь пайплайн (низкое разрешение, переснять нельзя), Evaluate left/right port, таблицы порогов
- [ ] Шаг 7. Отчёт (до 05.02) ← **сейчас здесь**
  - [x] Каркас с таблицами и скриншотами: [report/REPORT_TEMPLATE.docx](report/REPORT_TEMPLATE.docx) (собирается `report/build_template.py`)
  - [x] Отчёт заполнен: [report/Cirrhosis_Project_Report_Filled.docx](report/Cirrhosis_Project_Report_Filled.docx). Проверен 17.12: цифры совпадают с Azure; 8 ошибок формулировок исправлены, добавлен Appendix со скриншотом пайплайна на всю страницу
  - [x] Вставить 2–3 гистограммы из Azure в раздел 3.4: 18.12 вставлены Bilirubin, Age, Status (Figure 1–3, файлы `screenshots/hist_*.png`), старые рисунки стали Figure 4–5, под рисунками свой текст
  - [x] Dickson et al. (1989) и UCI сверены с PubMed / Europe PMC / страницей UCI (18.12): данные верны, пометка удалена, добавлены DOI
  - [x] Литобзор (19.12): свой абзац про research gap + источник Gerussi et al. (2022), Liver International, DOI 10.1111/liv.15141 (25 авторов, оформлено по APA). Ссылка на слайды Mańko убрана
  - [ ] Перечитать текст и переписать своими словами места, которые звучат как сгенерированные (правила курса про AI). 19.12 составлен список мест: в первую очередь абзац «From a practical…» (разд. 1), концовка разд. 7, «Of course…» (3.6), «Looking at…» (6.3), «In practical terms» (6.5), «to note honestly» (4.4), «This is essential…» (6.2), длинное предложение про confusion matrix (6.4); длинные тире в 2.2, 6.6, 7
  - [x] Сверить статистику в разделе 3.4 с Summarize Data в Azure (18.12): всё совпало, исправлено только SD Tryglicerides 65.2 → 65.1. Подробности в `pipeline_steps/01_summarize_data.md`
  - [ ] Мелочи: «40 – 60» → «40–60» (3.4); в 2.3 длинную ссылку на UCI можно заменить на (UCI Machine Learning Repository, 2023)
  - [ ] (по желанию) Проверка overfitting в Azure: Score Model на train (левый выход Split Data) + второй Evaluate; сравнить AUC train и test
  - [ ] Дата на титуле: сейчас 22-01-2027, сдача 05-02-2027 — решить, какую ставить
  - [ ] Консультация 20/21.01: показать пайплайн и результаты
  - [ ] **Перед отправкой вписать на титул своё имя и студенческий ID** (в файлах проекта стоит «Name Surname» без ID, потому что репозиторий на GitHub публичный)
  - [ ] Отправить отчёт до 05.02 на jmanko@kozminski.edu.pl

**Домашка King County (занятие 10):** для себя, не сдаётся. Готово: пайплайн в Azure (MAE 75 058, R² 0.834), полный отчёт `homework_kc/REPORT.docx`, короткий отчёт на простом английском без Python-графиков `homework_kc/REPORT_SHORT.docx`, каркас `homework_kc/REPORT_TEMPLATE.md`.

## Советы из курса
- В Azure задачи выполняются от 2 до 60 минут → лучше запускать **меньше, но крупных** jobs
- Результаты смотреть во вкладке **Pipelines → job → Preview data**, а не в Designer
- Не нормализовать всё подряд автоматически: сначала посмотреть, где есть выбросы
- «There are no routine statistical questions; only questionable statistical routines»
