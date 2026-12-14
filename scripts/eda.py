"""Make the class balance table and the word/character frequency figure."""

import os
import sys
from pathlib import Path

import click
import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.class_balance_table import class_balance_table


@click.command()
@click.option(
    "--train-data", type=str, required=True, help="Path to the training CSV file."
)
@click.option(
    "--write-to", type=str, required=True, help="Folder to save tables and figures."
)
def main(train_data, write_to):
    """Save a class balance table and a bar chart of mean feature frequencies."""
    train = pd.read_csv(train_data)
    tables = Path(write_to) / "tables"
    figures = Path(write_to) / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)

    class_balance = class_balance_table(
        train["spam"], labels={0: "Non-Spam (0)", 1: "Spam (1)"}
    )
    class_balance.to_csv(tables / "class_balance.csv", index_label="Class")

    features = {
        "char_freq_$": '"$"',
        "char_freq_!": '"!"',
        "word_freq_free": '"free"',
        "word_freq_remove": '"remove"',
        "word_freq_your": '"your"',
        "word_freq_hp": '"hp"',
    }
    means = train.groupby("spam")[list(features)].mean().T.rename(index=features)
    means.columns = ["Non-spam", "Spam"]

    ax = means.plot.bar(rot=0, color=["blue", "red"], figsize=(8, 4))
    ax.set_xlabel("Word or character")
    ax.set_ylabel("Mean frequency in email (%)")
    ax.legend(title="Email class")
    plt.tight_layout()
    plt.savefig(figures / "eda_word_char_means.png", dpi=150)


if __name__ == "__main__":
    main()