import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from survey_utils import (  # noqa: E402
    alpha_interpretation,
    build_ai_prompt,
    clean_columns,
    cronbach_alpha,
    excel_download,
    frequency_table,
    safe_excel_sheet_name,
)


def test_cronbach_alpha_hand_calculated_example():
    # Item variances (n-1): 1.6667 + 1.5833 = 3.25; total-score variance 6.25 -> alpha = 0.96
    alpha, n, k = cronbach_alpha(pd.DataFrame({"a": [1, 2, 3, 4], "b": [2, 3, 3, 5]}))
    assert alpha == pytest.approx(0.96)
    assert (n, k) == (4, 2)


def test_cronbach_alpha_matches_covariance_formula():
    rng = np.random.default_rng(1)
    latent = rng.normal(size=150)
    df = pd.DataFrame({f"Q{i}": latent + rng.normal(scale=0.8, size=150) for i in range(16, 24)})
    cov = df.cov().to_numpy()
    k = cov.shape[0]
    expected = k / (k - 1) * (1 - np.trace(cov) / cov.sum())
    assert cronbach_alpha(df)[0] == pytest.approx(expected)


def test_cronbach_alpha_undefined_cases():
    assert cronbach_alpha(pd.DataFrame({"a": [1, 2, 3]}))[0] is None
    assert cronbach_alpha(pd.DataFrame({"a": [2, 2], "b": [2, 2]}))[0] is None


def test_alpha_interpretation():
    assert alpha_interpretation(None) == "Not enough valid data"
    assert alpha_interpretation(0.91) == "Excellent reliability"
    assert alpha_interpretation(0.72) == "Acceptable reliability"
    assert alpha_interpretation(0.3) == "Poor reliability"


def test_frequency_table_counts_missing_and_sums_to_100():
    df = pd.DataFrame({"q": ["Agree", "Agree", None, "Disagree"]})
    table = frequency_table(df, "q").set_index("Response")
    assert table.loc["Agree", "Count"] == 2
    assert table.loc["Missing", "Count"] == 1
    assert table["Percentage"].sum() == pytest.approx(100.0)


def test_clean_columns_strips_and_deduplicates():
    df = pd.DataFrame([[1, 2, 3]], columns=["Q1 ", "\xa0Q1", "Gender"])
    cleaned = clean_columns(df)
    assert list(cleaned.columns) == ["Q1", "Q1_2", "Gender"]
    # Selecting a column now returns a Series, so frequency tables work.
    assert isinstance(cleaned["Q1"], pd.Series)
    assert frequency_table(cleaned, "Q1")["Count"].sum() == 1


def test_safe_excel_sheet_name_is_valid_and_unique():
    used = set()
    names = [safe_excel_sheet_name(n, used) for n in ["Q1: Age?", "Q1/ Age*", "x" * 40, "x" * 40, "", "Q1", "q1"]]
    assert all(len(n) <= 31 for n in names)
    assert not any(ch in n for n in names for ch in "[]:*?/\\")
    assert len({n.lower() for n in names}) == len(names)  # Excel sheet names are case-insensitive


def test_excel_download_writes_one_sheet_per_table():
    tables = {"Q1": pd.DataFrame({"a": [1]}), "q1": pd.DataFrame({"b": [2]}), "Q2?": pd.DataFrame({"c": [3]})}
    sheets = pd.read_excel(io.BytesIO(excel_download(tables)), sheet_name=None)
    assert len(sheets) == 3


def test_build_ai_prompt_contains_only_supplied_numbers():
    df = pd.DataFrame({"q": ["Yes", "No", "Yes"]})
    prompt = build_ai_prompt("Interpret", df, question="q", summary=frequency_table(df, "q"))
    assert "Sample size:\n3" in prompt
    assert "Do not invent data" in prompt
