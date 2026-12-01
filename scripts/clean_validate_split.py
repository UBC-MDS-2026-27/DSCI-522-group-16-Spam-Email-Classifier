"""Clean the raw Spambase data and split it into training and test sets."""

from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split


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