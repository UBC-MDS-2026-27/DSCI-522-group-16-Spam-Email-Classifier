def readable_feature_name(name):
    """Convert a raw UCI Spambase feature name into a human-readable label.

    Parameters
    ----------
    name : str
        Raw feature column name from the Spambase dataset (e.g.,
        ``"word_freq_remove"``, ``"char_freq_$"``, or
        ``"capital_run_length_average"``).

    Returns
    -------
    str
        Readable label formatted as ``"word: <term>"``,
        ``"character: <char>"``, or ``"capital run length (<stat>)"``.

    Raises
    ------
    TypeError
        If ``name`` is not a string.
    ValueError
        If ``name`` does not match a known Spambase feature prefix or has
        an empty suffix.
    """
