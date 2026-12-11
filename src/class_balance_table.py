import pandas as pd


def class_balance_table(y, labels=None):
    """Count how many observations fall in each class.

    Parameters
    ----------
    y : pandas.Series
        The target column, one value per observation.
    labels : dict, optional
        Display names for the classes, e.g. {0: "Non-Spam (0)", 1: "Spam (1)"}.

    Returns
    -------
    pandas.DataFrame
        One row per class (sorted), with columns "Count" and
        "Proportion" (rounded to 4 decimals).

    Raises
    ------
    TypeError
        If y is not a pandas Series.
    ValueError
        If y is empty.
    """
    if not isinstance(y, pd.Series):
        raise TypeError("y must be a pandas Series")
    if y.empty:
        raise ValueError("y must not be empty")

    counts = y.value_counts().sort_index()
    table = pd.DataFrame(
        {"Count": counts, "Proportion": (counts / counts.sum()).round(4)}
    )
    if labels is not None:
        table = table.rename(index=labels)
    return table