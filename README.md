# AI Survey Dashboard (prototype)

A single-file Streamlit app for analysing an Excel questionnaire: frequency tables, filters, crosstabs, Cronbach's alpha and optional AI-written interpretation.

> **Status:** early prototype (May 2026), kept for reference. Development continues in
> **[survey-pro-ai-analytics-app](https://github.com/yassser969-debug/survey-pro-ai-analytics-app)**, which adds CSV support, multi-file comparison, data-quality auditing, open-text analysis and a larger test suite.

## Why it exists

It was built to speed up the descriptive and reliability analysis of a questionnaire for academic research, replacing repetitive manual work in Excel/SPSS for the first pass over the data.

## Features

| Tab | What it does |
|---|---|
| Overview | Responses, variables, and missing values per variable. |
| Single Question | Frequency table with bar or pie chart. |
| Filtered Analysis | Frequency table for one question, filtered by the value of another. |
| Crosstab | Count and percentage tables (by row, column or total) with a grouped bar chart. |
| Cronbach Alpha | Reliability for selected Likert items (columns starting `Q16`–`Q23` are pre-selected). |
| AI Report | Optional OpenAI-generated interpretation of the tables above. |
| Download | One Excel workbook with a frequency table for every column. |

## Tech stack

Python · Streamlit · pandas · Plotly · openpyxl · OpenAI Python SDK · pytest

```
app.py            Streamlit UI and OpenAI calls
survey_utils.py   Pure helpers: column cleaning, frequency tables, Cronbach's alpha,
                  AI prompt building, Excel export
tests/            pytest suite for survey_utils.py
```

## Installation

```bash
git clone https://github.com/yassser969-debug/survey-ai-dashboard.git
cd survey-ai-dashboard
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then upload an `.xlsx` file whose first row contains the question names.

## Configuration

AI features are optional. Provide an OpenAI API key in one of three ways (first match wins):

1. `OPENAI_API_KEY` in `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example`), or in your host's secrets settings;
2. the "OpenAI API Key" field in the sidebar;
3. the `OPENAI_API_KEY` environment variable.

Set `OPENAI_MODEL` to a model available on your account. Never commit `.streamlit/secrets.toml`.

## Statistical notes

- Frequency percentages are calculated over all rows, with blanks counted as `Missing`.
- Cronbach's alpha uses sample variances and listwise deletion (only rows with all selected items answered). Results are descriptive; no significance tests are run.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -q
```

Tests verify Cronbach's alpha against a hand-calculated value and the covariance formula, frequency tables, column de-duplication and Excel sheet naming. They run on every push via GitHub Actions.

## Privacy

- The uploaded file is processed in memory for the current session.
- When an AI button is pressed, the relevant frequency / crosstab tables, sample size and any research notes you type are sent to the OpenAI API. Category labels are included, so avoid columns that contain personal data.
- If a key is stored in deployment secrets, every visitor to that deployment uses it.

## Known limitations

- Excel (`.xlsx`) input only; one file at a time.
- Default Likert item selection assumes a specific questionnaire layout (`Q16`–`Q23`).
- No automated handling of reverse-coded items.

## Licence

No licence has been chosen yet; default copyright applies.

## AI-assisted development

Built with AI coding assistants under the author's direction. The 2026 refactoring, tests and documentation were prepared with Anthropic Claude Code.
