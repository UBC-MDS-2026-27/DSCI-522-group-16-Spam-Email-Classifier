import pandas as pd
import pytest

from src.class_balance_table import class_balance_table


def test_counts_and_proportions():
    table = class_balance_table(pd.Series([0, 0, 0, 1, 1]))
    assert table["Count"].tolist() == [3, 2]
    assert table["Proportion"].tolist() == [0.6, 0.4]


def test_labels_renamed():
    table = class_balance_table(pd.Series([0, 1]), labels={0: "Ham", 1: "Spam"})
    assert table.index.tolist() == ["Ham", "Spam"]


def test_single_class():
    table = class_balance_table(pd.Series([1, 1, 1]))
    assert len(table) == 1
    assert table["Proportion"].iloc[0] == 1.0


def test_not_a_series():
    with pytest.raises(TypeError):
        class_balance_table([0, 1, 1])


def test_empty_series():
    with pytest.raises(ValueError):
        class_balance_table(pd.Series([], dtype=int))