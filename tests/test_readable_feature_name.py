import pytest

from src.readable_feature_name import readable_feature_name


def test_word_feature():
    assert readable_feature_name("word_freq_remove") == "word: remove"


def test_char_feature():
    assert readable_feature_name("char_freq_$") == "character: $"


def test_capital_run_length_feature():
    assert (
        readable_feature_name("capital_run_length_average")
        == "capital run length (average)"
    )


def test_edge_cases():
    assert readable_feature_name("word_freq_000") == "word: 000"
    assert readable_feature_name("char_freq_;") == "character: ;"


def test_non_string_raises_type_error():
    with pytest.raises(TypeError):
        readable_feature_name(123)


def test_unknown_prefix_raises_value_error():
    with pytest.raises(ValueError):
        readable_feature_name("unknown_feature")