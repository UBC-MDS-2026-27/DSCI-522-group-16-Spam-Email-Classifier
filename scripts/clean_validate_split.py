"""Clean the raw Spambase data, validate it, and split into train/test sets."""

import warnings
from pathlib import Path

import click
import numpy as np
import pandas as pd
import pandera.pandas as pa
import pointblank as pb
from sklearn.model_selection import train_test_split

# All 57 UCI Spambase features (id=94) plus target "spam" (renamed from "Class")
FEATURE_COLUMNS = [
    "word_freq_make",
    "word_freq_address",
    "word_freq_all",
    "word_freq_3d",
    "word_freq_our",
    "word_freq_over",
    "word_freq_remove",
    "word_freq_internet",
    "word_freq_order",
    "word_freq_mail",
    "word_freq_receive",
    "word_freq_will",
    "word_freq_people",
    "word_freq_report",
    "word_freq_addresses",
    "word_freq_free",
    "word_freq_business",
    "word_freq_email",
    "word_freq_you",
    "word_freq_credit",
    "word_freq_your",
    "word_freq_font",
    "word_freq_000",
    "word_freq_money",
    "word_freq_hp",
    "word_freq_hpl",
    "word_freq_george",
    "word_freq_650",
    "word_freq_lab",
    "word_freq_labs",
    "word_freq_telnet",
    "word_freq_857",
    "word_freq_data",
    "word_freq_415",
    "word_freq_85",
    "word_freq_technology",
    "word_freq_1999",
    "word_freq_parts",
    "word_freq_pm",
    "word_freq_direct",
    "word_freq_cs",
    "word_freq_meeting",
    "word_freq_original",
    "word_freq_project",
    "word_freq_re",
    "word_freq_edu",
    "word_freq_table",
    "word_freq_conference",
    "char_freq_;",
    "char_freq_(",
    "char_freq_[",
    "char_freq_!",
    "char_freq_$",
    "char_freq_#",
    "capital_run_length_average",
    "capital_run_length_longest",
    "capital_run_length_total",
]
ALL_COLUMNS = FEATURE_COLUMNS + ["spam"]

FREQ_COLUMNS = [
    c for c in FEATURE_COLUMNS if c.startswith(("word_freq_", "char_freq_"))
]
CAP_RUN_AVG_COL = "capital_run_length_average"
CAP_RUN_INT_COLS = ["capital_run_length_longest", "capital_run_length_total"]


def validate_file_format(raw_data: str) -> None:
    """1. Verify input file exists and has a .csv extension (stop on failure)."""
    path = Path(raw_data)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Raw data file not found: {path}")
    if path.suffix.lower() != ".csv":
        raise ValueError(f"Expected a .csv file format, got '{path.suffix}'")


def build_pre_split_schema() -> pa.DataFrameSchema:
    """Build Pandera schema covering column names, types, categories, ranges, and target dist."""
    columns: dict[str, pa.Column] = {}

    for col in FREQ_COLUMNS:
        columns[col] = pa.Column(
            float,
            nullable=True,
            coerce=True,
            checks=[
                # No outlier or anomalous values: frequencies are non-negative percentages
                pa.Check.ge(0.0, error=f"{col} has negative frequency"),
                pa.Check.le(100.0, error=f"{col} exceeds 100% frequency"),
            ],
        )

    columns[CAP_RUN_AVG_COL] = pa.Column(
        float,
        nullable=True,
        coerce=True,
        checks=[
            pa.Check.ge(1.0, error="capital_run_length_average must be >= 1.0"),
            pa.Check.le(5000.0, error="capital_run_length_average unusually high"),
        ],
    )

    for col in CAP_RUN_INT_COLS:
        columns[col] = pa.Column(
            int,
            nullable=True,
            coerce=True,
            checks=[
                pa.Check.ge(1, error=f"{col} must be >= 1"),
                pa.Check.le(100000, error=f"{col} unusually high"),
            ],
        )

    # Correct category levels & target distribution (warn on distribution drift)
    columns["spam"] = pa.Column(
        int,
        nullable=True,
        coerce=True,
        checks=[
            pa.Check.isin([0, 1], error="spam must be binary 0 or 1"),
            pa.Check(
                lambda s: s.dropna().nunique() == 2,
                error="spam must contain both class levels (0 and 1), not a single value",
            ),
            pa.Check(
                lambda s: 0.20 <= float(s.dropna().mean()) <= 0.60,
                error="spam positive rate outside expected [0.20, 0.60] range",
                raise_warning=True,
            ),
        ],
    )

    # Correct column names & data types
    return pa.DataFrameSchema(
        columns=columns,
        strict=True,
        coerce=True,
    )


def run_pre_split_pointblank_checks(data: pd.DataFrame) -> None:
    """Run Pointblank checks for empty rows, missingness, and duplicates."""
    if len(data) == 0:
        raise ValueError("Dataset is empty (0 rows).")

    # No empty observations (rows where every column is null)
    all_null_mask = data.isna().all(axis=1)
    if all_null_mask.any():
        raise ValueError(
            f"Found {int(all_null_mask.sum())} completely empty observation(s)."
        )

    # Missingness not beyond expected threshold (<= 1% missing per column)
    pb_missing = (
        pb.Validate(
            data=data,
            thresholds=pb.Thresholds(warning=0.005, error=0.01, critical=0.01),
        )
        .col_vals_not_null(columns=ALL_COLUMNS)
        .interrogate()
    )
    try:
        pb_missing.assert_below_threshold(level="error")
    except AssertionError as error:
        raise RuntimeError(
            "Missingness exceeded the allowed threshold (1%) in one or more columns."
        ) from error

    # No duplicate observations
    pb_dupes = (
        pb.Validate(
            data=data,
            thresholds=pb.Thresholds(warning=0.0),
        )
        .rows_distinct()
        .interrogate()
    )
    try:
        pb_dupes.assert_below_threshold(level="warning")
    except AssertionError:
        warnings.warn(
            "Duplicate rows detected in dataset; continuing pipeline.",
            UserWarning,
        )


def build_train_correlation_schema() -> pa.DataFrameSchema:
    """Correlation checks on TRAINING data only."""

    def check_target_feature_corr(df: pd.DataFrame) -> bool:
        # Target vs. features correlation check on train split only
        numeric_df = df[ALL_COLUMNS].apply(pd.to_numeric, errors="coerce")
        corrs = numeric_df.corr(method="pearson")["spam"].drop("spam").abs()
        max_corr = float(corrs.max())
        if max_corr > 0.85:
            warnings.warn(
                f"High target-feature correlation detected in train set (max |r| = {max_corr:.3f}).",
                UserWarning,
            )
        return True

    def check_feature_feature_corr(df: pd.DataFrame) -> bool:
        # Feature vs. feature correlation check on train split only
        feat_df = df[FEATURE_COLUMNS].apply(pd.to_numeric, errors="coerce")
        corr_matrix = feat_df.corr(method="pearson").abs()
        upper_vals = corr_matrix.values[np.triu_indices_from(corr_matrix.values, k=1)]
        max_pair_corr = float(np.nanmax(upper_vals))
        if max_pair_corr > 0.95:
            warnings.warn(
                f"High feature-feature correlation detected in train set (max |r| = {max_pair_corr:.3f}).",
                UserWarning,
            )
        return True

    return pa.DataFrameSchema(
        checks=[
            pa.Check(check_target_feature_corr, raise_warning=True),
            pa.Check(check_feature_feature_corr, raise_warning=True),
        ]
    )


@click.command()
@click.option(
    "--raw-data", type=str, required=True, help="Path to the raw Spambase CSV file."
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save the training and test CSV files.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.2,
    help="Fraction of the data to use for the test set.",
)
@click.option("--seed", type=int, default=522, help="Random seed for the split.")
def main(raw_data, write_to, test_size, seed):
    """Validate and clean raw Spambase data, split, and run train-only checks."""
    # Correct data file format
    validate_file_format(raw_data)

    data = pd.read_csv(raw_data).rename(columns={"Class": "spam"})

    # Schema, types, ranges, category levels, and target distribution
    pre_split_schema = build_pre_split_schema()
    data = pre_split_schema.validate(data)

    # Empty rows, missingness threshold, and duplicates
    run_pre_split_pointblank_checks(data)

    # Split before any correlation checks so test data is never inspected
    train, test = train_test_split(
        data, test_size=test_size, stratify=data["spam"], random_state=seed
    )

    # Correlation checks on TRAINING data only (no test data leakage)
    train_corr_schema = build_train_correlation_schema()
    train = train_corr_schema.validate(train)

    Path(write_to).mkdir(parents=True, exist_ok=True)
    train.to_csv(Path(write_to) / "spambase_train.csv", index=False)
    test.to_csv(Path(write_to) / "spambase_test.csv", index=False)


if __name__ == "__main__":
    main()