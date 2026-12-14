# 00. Загрузка датасета в Azure

## Что делаем
Загружаем файл [data/cirrhosis.csv](../data/cirrhosis.csv) в Azure ML как data asset и перетаскиваем его на холст Designer.

## Как (в Azure)
1. ml.azure.com → свой workspace → слева **Data** → **+ Create**.
2. Name: `cirrhosis`, Type: **Tabular**.
3. Source: **From local files** → выбрать `cirrhosis.csv`.
4. Settings: File format **Delimited**, Delimiter **Comma**, Column headers **Use headers from the first file**.
5. Schema: проверить, что колонки с `NA` (Cholesterol, Copper и др.) получили числовой тип, а не String.
6. **Create**. Потом в **Designer** открыть новый пайплайн → слева **Data** → перетащить `cirrhosis` на холст.
7. Правый клик по датасету → **Preview data**: должно быть **418 rows, 20 columns**.

## Что получилось
- **418 строк × 20 колонок.**
- Типы: 13 числовых (ID, N_Days, Age, Bilirubin, Cholesterol, Albumin, Copper, Alk_Phos, SGOT, Tryglicerides, Platelets, Prothrombin, Stage) и 7 строковых (Status, Drug, Sex, Ascites, Hepatomegaly, Spiders, Edema).
- Пропуски в файле записаны как `NA`. Azure должен считать их **пропусками** (missing), а не текстом.

## Зачем
Без загрузки Azure не видит данных. Проверка типов сразу при загрузке важна: если колонка с `NA` станет String, Summarize Data не посчитает для неё mean и SD, а Clean Missing Data не сможет поставить медиану.

## Для отчёта
- Шаблон сл. 18: «The dataset contains **418** cases and **20** features. Raw dataset contains **13 numeric** and **7 string** features» (проверить в Azure).
- Источник: Mayo Clinic, исследование первичного билиарного цирроза (PBC), 1974–1984. 312 пациентов участвовали в испытании препарата (D-penicillamine против Placebo), ещё 106 не участвовали, у них измерены только базовые показатели. Поэтому у 106 строк пропущены Drug, Ascites, Hepatomegaly, Spiders и др.
- Стабильность: данные старые (1974–1984), подходы к лечению изменились (например, трансплантация печени стала обычной практикой), поэтому как основу для решений сегодня данные использовать нельзя. Учебная оценка: **low/medium**, обосновать в отчёте.

## Если что-то не так
- Если Status или Stage стали «String» — это нормально, типы исправим в шагах 02 и 07 (Edit Metadata).
- Если числовая колонка стала String из-за `NA`: пересоздать data asset и в Settings/Schema указать тип **Decimal**. Можно проверить и в Summarize Data (шаг 01): у String-колонки не будет Mean.
