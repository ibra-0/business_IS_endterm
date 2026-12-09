# AI experiment — executed results

- Rows: 1,000 synthetic examples; 9 columns (8 input features plus target `overdue`).
- Split: 750 training / 250 test records; stratified, random_state=42.
- Model: scikit-learn `LogisticRegression(max_iter=1000, class_weight='balanced')`.
- Baseline: `DummyClassifier(strategy='most_frequent')`.
- Baseline test metrics: accuracy 0.616, precision 0.000, recall 0.000, F1 0.000, ROC-AUC 0.500.
- Logistic regression: accuracy 0.636, precision 0.523, recall 0.604, F1 0.560, ROC-AUC 0.698 (rounded in the authored report to 0.70).
- Confusion matrix (actual rows, predicted columns): [[101, 53], [38, 58]].
- Decision rule output: 84/250 test cases (33.6%) auto-approve eligible; their overdue rate is 0.214 vs 0.384 overall.

The notebook ran with a temporary working directory, preserving the repository CSV. The experiment's features and outcome labels are generated synthetically; these results do not estimate KBTU library performance. The model is not integrated into the backend. A librarian remains responsible for high-risk cases and loans with holds.
