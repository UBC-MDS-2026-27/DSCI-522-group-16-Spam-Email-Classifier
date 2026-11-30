"""Download the UCI Spambase dataset and save it as a CSV file."""

from pathlib import Path

import click
import pandas as pd
from ucimlrepo import fetch_ucirepo


@click.command()
@click.option("--dataset-id", type=int, default=94, help="UCI dataset ID (94 is Spambase).")
@click.option("--write-to", type=str, required=True, help="Path to save the raw CSV file.")
def main(dataset_id, write_to):
    """Download the dataset and save the features and target to one CSV file."""
    data = fetch_ucirepo(id=dataset_id)
    raw = pd.concat([data.data.features, data.data.targets], axis=1)

    Path(write_to).parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(write_to, index=False)


if __name__ == "__main__":
    main()