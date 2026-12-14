"""Fit a logistic regression spam classifier and evaluate it on the test set."""

import os
import pickle
import sys
from pathlib import Path

import click
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.readable_feature_name import readable_feature_name


@click.command()
@click.option(
    "--train-data", type=str, required=True, help="Path to the training CSV file."
)
@click.option("--test-data", type=str, required=True, help="Path to the test CSV file.")
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save tables, figures and the fitted model.",
)
@click.option("--seed", type=int, default=522, help="Random seed for reproducibility.")
def main(train_data, test_data, write_to, seed):
    """Cross-validate and fit the model, then save scores, figures and the model."""
    train = pd.read_csv(train_data)
    test = pd.read_csv(test_data)
    X_train, y_train = train.drop(columns="spam"), train["spam"]
    X_test, y_test = test.drop(columns="spam"), test["spam"]

    tables = Path(write_to) / "tables"
    figures = Path(write_to) / "figures"
    models = Path(write_to) / "models"
    for folder in [tables, figures, models]:
        folder.mkdir(parents=True, exist_ok=True)

    clf = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("logreg", LogisticRegression(max_iter=1000, random_state=seed)),
        ]
    )

    # Hyperparameter tuning and cross-validation on the training set
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    metrics = ["accuracy", "precision", "recall", "f1", "roc_auc"]
    param_grid = {"logreg__C": np.logspace(-3, 2, 11)}
    search = GridSearchCV(
        clf,
        param_grid=param_grid,
        cv=cv,
        scoring=metrics,
        refit="f1",
        return_train_score=True,
        n_jobs=-1,
    )
    search.fit(X_train, y_train)

    best_idx = search.best_index_
    best_clf = search.best_estimator_

    cv_table = pd.DataFrame(
        {
            "5-Fold CV Mean": [
                round(search.cv_results_[f"mean_test_{m}"][best_idx], 4)
                for m in metrics
            ],
            "5-Fold CV SD": [
                round(search.cv_results_[f"std_test_{m}"][best_idx], 4)
                for m in metrics
            ],
            "Train Mean": [
                round(search.cv_results_[f"mean_train_{m}"][best_idx], 4)
                for m in metrics
            ],
        },
        index=[m.upper() for m in metrics],
    )
    dummy = DummyClassifier(strategy="most_frequent")
    dummy_scores = cross_validate(dummy, X_train, y_train, cv=cv, scoring=metrics)
    cv_table["Dummy CV Mean"] = [
        round(dummy_scores[f"test_{m}"].mean(), 4) for m in metrics
    ]
    cv_table.to_csv(tables / "cv_scores.csv", index_label="Metric")

    best_params = pd.DataFrame(
        {
            "best_C": [round(float(search.best_params_["logreg__C"]), 6)],
            "best_cv_f1": [round(float(search.best_score_), 4)],
        }
    )
    best_params.to_csv(tables / "best_params.csv", index=False)

    # Score the refitted best estimator on the test set
    y_pred = best_clf.predict(X_test)
    y_prob = best_clf.predict_proba(X_test)[:, 1]

    test_table = pd.DataFrame(
        {
            "Metric": ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
            "Test Score": [
                accuracy_score(y_test, y_pred),
                precision_score(y_test, y_pred),
                recall_score(y_test, y_pred),
                f1_score(y_test, y_pred),
                roc_auc_score(y_test, y_prob),
            ],
        }
    ).round(4)
    test_table.to_csv(tables / "test_scores.csv", index=False)

    # Confusion matrix and ROC curve
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ConfusionMatrixDisplay.from_predictions(
        y_test,
        y_pred,
        display_labels=["Non-Spam (0)", "Spam (1)"],
        ax=axes[0],
        cmap="Blues",
        colorbar=False,
    )
    axes[0].set_title("Test Set Confusion Matrix")
    RocCurveDisplay.from_predictions(
        y_test, y_prob, ax=axes[1], name="Logistic Regression"
    )
    axes[1].plot(
        [0, 1], [0, 1], linestyle="--", color="gray", label="Chance (AUC = 0.50)"
    )
    axes[1].set_title("Test Set ROC Curve")
    axes[1].legend(loc="lower right")
    plt.tight_layout()
    fig.savefig(figures / "confusion_matrix_roc.png", dpi=150)
    plt.close(fig)

    # Standardized coefficients
    coefs = best_clf.named_steps["logreg"].coef_[0]
    coef_df = pd.DataFrame(
        {
            "feature": [readable_feature_name(col) for col in X_train.columns],
            "coefficient": coefs,
            "odds_ratio_1sd": np.exp(coefs),
        }
    )
    coef_df.nlargest(8, "coefficient").round(4).to_csv(
        tables / "top_spam_features.csv", index=False
    )
    coef_df.nsmallest(8, "coefficient").round(4).to_csv(
        tables / "top_ham_features.csv", index=False
    )

    top_15 = coef_df.loc[coef_df["coefficient"].abs().nlargest(15).index].iloc[::-1]
    colors = ["#c0392b" if c > 0 else "#2980b9" for c in top_15["coefficient"]]
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.barh(top_15["feature"], top_15["coefficient"], color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Standardized Coefficient (Log-Odds per 1 SD)")
    ax.set_title("Top 15 Strongest Predictors by Magnitude")

    legend_handles = [
        Patch(facecolor="#c0392b", label="Spam (positive)"),
        Patch(facecolor="#2980b9", label="Non-spam (negative)"),
    ]
    ax.legend(handles=legend_handles, title="Association", loc="best")
        
    plt.tight_layout()
    fig.savefig(figures / "top_predictors.png", dpi=150)
    plt.close(fig)

    with open(models / "spam_pipeline.pickle", "wb") as f:
        pickle.dump(best_clf, f)


if __name__ == "__main__":
    main()