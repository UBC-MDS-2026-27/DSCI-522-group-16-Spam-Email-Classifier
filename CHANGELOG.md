# Changelog

Changes made in Milestone 4 in response to TA and peer review feedback.

## TA feedback

- **Milestone 1, Spelling and Grammar:** added missing hyphens (5-fold cross-validation, real-world, held-aside), spelled out UCI, ROC AUC and SD, and used consistent spelling. ([#54](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/54))
- **Milestone 1, Results:** hid the pandas index column in Tables 1-5, renamed the snake_case headers in Tables 4-5, and rounded all tables to 4 decimals. ([#54](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/54))
- - **Milestone 1, Figures:** added a legend to Figure 3 and replaced raw feature names with readable labels. ([#59](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/59))
- **Milestone 2, Reproducibility:** the README gave the wrong report path. Rewrote the usage section to use `make all`, `make clean` and `make test`, with the correct path `docs/analysis/spam-email-classifier-report.html`. ([#56](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/56))

## Peer review feedback

All reviews are in [data-analysis-review-2026 #16](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/16).

- **arabella221b-dot:** added a median imputer to the model pipeline. ([#50](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/50))
- **howardzijiesong:** added a dummy classifier baseline to the cross-validation table. ([#51](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/51))
- **howardzijiesong:** made the feature names in Figure 3 (and Tables 4–5) readable (for example, "word: remove") using the new `readable_feature_name` function. ([#59](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/59))
- **rlee822:** added training scores to the cross-validation table to check for overfitting. ([#52](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/52))
- **KangjuSun:** added an `analysis-run` service and a README note so the analysis can be run without an ssh key. ([#53](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/53))
- **rlee822:** described the pre-split and train-only data validation checks in the report. ([#61](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/61))
- **rlee822:** tuned the logistic regression regularization parameter `C` with `GridSearchCV` and documented the selected value in the report. ([#63](https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier/pull/63))
