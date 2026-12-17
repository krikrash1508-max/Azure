# 15. Алгоритмы: Two-Class Logistic Regression и Two-Class Boosted Decision Tree

## Что делаем
Ставим **два** алгоритма классификации и потом сравниваем их в одном Evaluate Model (шаг 18). Target `Died` имеет два значения (умер / жив), поэтому нужны модули **Two-Class**.

## Как (в Azure)
Оба модуля — слева в **Machine Learning Algorithms → Classification**. Поставить рядом, сбоку от Split Data.
У этих модулей **нет входа**, только **один выход** внизу (Untrained model). Он идёт в **левый** вход Train Model (шаг 16).

**A. Two-Class Logistic Regression** (всё по умолчанию):
- Create trainer mode: **Single Parameter**
- Optimization tolerance: 1E-07; L1 regularization weight: **1**; L2 regularization weight: **1**
- Memory size for L-BFGS: 20; Random number seed: **123**

**B. Two-Class Boosted Decision Tree** (всё по умолчанию):
- Create trainer mode: **Single Parameter**
- Maximum number of leaves per tree: **20**; Minimum number of samples per leaf node: **10**
- Learning rate: **0.2**; Number of trees constructed: **100**; Random number seed: **123**

## Почему эти два
| Критерий (занятие 9) | Logistic Regression | Boosted Decision Tree |
|---|---|---|
| Accuracy | хорошая на малых данных | часто выше, но на 400 строках легко переобучается |
| Training time | секунды | секунды |
| Linearity | предполагает, что классы делит «прямая» | находит нелинейные связи и пороги сама |
| Parameters | почти нет | много (деревья, листья, learning rate) |
| Интерпретация | веса = вклад признака → можно проверить гипотезу | сложнее объяснить |

- **Logistic Regression** — базовая, понятная модель. Её веса показывают, какие признаки повышают риск смерти, это прямо проверяет гипотезу (Dickson et al., 1989).
- **Boosted Decision Tree** — сильная нелинейная модель для сравнения: даёт ли сложность выигрыш на наших данных.
- Обе выдают **вероятность 0–1** (Scored Probabilities), поэтому для обеих считаются ROC и AUC.

## Ожидаемо (Python)
Среднее по 50 случайным разбиениям 75/25 ([analysis/ml_output.txt](../analysis/ml_output.txt)):

| Модель | Accuracy | Precision | Recall | F1 | AUC | AUC на train |
|---|---|---|---|---|---|---|
| Logistic Regression | 0.79 | 0.78 | 0.61 | 0.68 | **0.85** | 0.86 |
| Boosted Decision Tree | 0.78 | 0.72 | 0.66 | 0.69 | 0.82 | **1.00** |

Модели близки. Logistic Regression немного лучше по AUC, а дерево на train даёт AUC = 1.0, то есть **запоминает** обучающие данные (overfitting). Это главный аргумент в пользу Logistic Regression на 400 строках.

## Для отчёта
Какие два алгоритма и почему (таблица по критериям выбора, занятие 9), настройки по умолчанию.
