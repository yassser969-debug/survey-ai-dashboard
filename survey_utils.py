"""Pure data-processing helpers for the AI Survey Dashboard (no Streamlit dependency)."""

import io
import re

import pandas as pd


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace / non-breaking spaces from column names and de-duplicate them.

    Duplicate names get a numeric suffix (``Q1``, ``Q1_2``) so that selecting a column
    always returns a single Series.
    """
    df = df.copy()
    cleaned = df.columns.astype(str).str.replace("\xa0", "", regex=False).str.strip()
    seen = {}
    unique = []
    for col in cleaned:
        seen[col] = seen.get(col, 0) + 1
        unique.append(col if seen[col] == 1 else f"{col}_{seen[col]}")
    df.columns = unique
    return df


def frequency_table(df: pd.DataFrame, column: str) -> pd.DataFrame:
    data = df[column].fillna("Missing").astype(str).str.strip()
    counts = data.value_counts(dropna=False)
    total = len(data)

    return pd.DataFrame({
        "Response": counts.index,
        "Count": counts.values,
        "Percentage": (counts.values / total * 100).round(1) if total else 0,
    })


def cronbach_alpha(data: pd.DataFrame):
    numeric_data = data.apply(pd.to_numeric, errors="coerce").dropna()
    k = numeric_data.shape[1]
    n = len(numeric_data)

    if k < 2 or n < 2:
        return None, n, k

    item_variances = numeric_data.var(axis=0, ddof=1)
    total_variance = numeric_data.sum(axis=1).var(ddof=1)

    if total_variance == 0 or pd.isna(total_variance):
        return None, n, k

    alpha = (k / (k - 1)) * (1 - item_variances.sum() / total_variance)
    return float(alpha), n, k


def alpha_interpretation(alpha):
    if alpha is None:
        return "Not enough valid data"
    if alpha >= 0.90:
        return "Excellent reliability"
    if alpha >= 0.80:
        return "Good reliability"
    if alpha >= 0.70:
        return "Acceptable reliability"
    if alpha >= 0.60:
        return "Questionable reliability"
    return "Poor reliability"


def build_ai_prompt(task, df, question=None, summary=None, alpha=None, alpha_label=None, extra_context=""):
    sample_size = len(df)

    if summary is not None:
        summary_text = summary.to_string(index=False)
    else:
        summary_text = "No summary table provided."

    return f"""
You are an academic survey data analyst.

Task:
{task}

Rules:
- Use only the numbers provided below.
- Do not invent data, statistics, tests, or conclusions.
- Mention limitations clearly, especially small sample size.
- Write in a formal academic style.
- Keep the interpretation concise and useful for a research report.
- If the evidence is weak, say it is weak.

Sample size:
{sample_size}

Question:
{question}

Results table:
{summary_text}

Cronbach's Alpha:
{alpha}

Alpha interpretation:
{alpha_label}

Additional context:
{extra_context}
"""


def safe_excel_sheet_name(name: str, existing_names=None) -> str:
    if existing_names is None:
        existing_names = set()

    name = str(name)
    name = re.sub(r'[\[\]\:\*\?\/\\]', "_", name)
    name = name[:31].strip()

    if not name:
        name = "Sheet"

    original_name = name
    counter = 1

    # Excel treats sheet names case-insensitively ("Q1" and "q1" clash).
    while name.lower() in {existing.lower() for existing in existing_names}:
        suffix = f"_{counter}"
        name = original_name[:31 - len(suffix)] + suffix
        counter += 1

    existing_names.add(name)
    return name


def excel_download(all_tables: dict) -> bytes:
    output = io.BytesIO()
    used_sheet_names = set()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, table in all_tables.items():
            safe_name = safe_excel_sheet_name(name, used_sheet_names)
            table.to_excel(writer, sheet_name=safe_name, index=False)

    return output.getvalue()
