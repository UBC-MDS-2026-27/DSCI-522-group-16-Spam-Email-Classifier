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
    if not isinstance(name, str):
        raise TypeError("name must be a string")

    prefixes = [
        ("word_freq_", lambda s: f"word: {s}"),
        ("char_freq_", lambda s: f"character: {s}"),
        ("capital_run_length_", lambda s: f"capital run length ({s})"),
    ]

    for prefix, formatter in prefixes:
        if name.startswith(prefix):
            suffix = name[len(prefix) :]
            if not suffix:
                raise ValueError(f"Feature name is missing a suffix: {name!r}")
            return formatter(suffix)

    raise ValueError(f"Unknown feature name format: {name!r}")