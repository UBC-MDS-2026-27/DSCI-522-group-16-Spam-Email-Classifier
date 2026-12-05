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
    """Rename the target to spam, then save a stratified train/test split."""
    data = pd.read_csv(raw_data).rename(columns={"Class": "spam"})

    # Data validation checks on the full data (step 2) go here.

    train, test = train_test_split(
        data, test_size=test_size, stratify=data["spam"], random_state=seed
    )

    # Correlation checks on the training data only (step 2) go here.

    Path(write_to).mkdir(parents=True, exist_ok=True)
    train.to_csv(Path(write_to) / "spambase_train.csv", index=False)
    test.to_csv(Path(write_to) / "spambase_test.csv", index=False)


if __name__ == "__main__":
    main()