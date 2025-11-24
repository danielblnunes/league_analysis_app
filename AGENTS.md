# Agent Guidelines for League Analysis App

## Build/Run Commands
- **Install dependencies**: `uv sync` or `pip install -e .`
- **Run app (edit mode)**: `marimo edit app.py`
- **Run app (read-only)**: `marimo run app.py`
- **Run specific notebook**: `marimo edit participation.py`
- **Docker build**: `docker build -t league-analysis-app .`
- **Docker run**: `docker run --env-file .env -p 8080:8080 league-analysis-app`

## Test Commands
No test suite currently configured. To add tests, create `tests/` directory and use pytest.

## Code Style

### Import Organization
Group imports: standard library → third-party → local modules. Example from codebase:
```python
import marimo as mo
from deltalake import DeltaTable
import pandas as pd
import plotly.graph_objects as go
from utils.utils import fuzzy_merge, gini_coefficient
```

### Naming Conventions
- **Functions**: `snake_case` (e.g., `compute_group_metrics`, `fuzzy_merge`)
- **Variables**: `snake_case` (e.g., `combined_df`, `market_value_df`)
- **Classes**: `PascalCase` (not prevalent in this codebase)
- **Constants**: `UPPER_SNAKE_CASE` or lowercase for module-level mappings

### Type Hints
Use type hints where possible, especially for function parameters and returns:
```python
def compute_group_metrics(df: pd.DataFrame, team_cols=["league_name"], dimension_cols=["age_group"]) -> pd.DataFrame:
```

### DataFrames
- Prefer method chaining with `.assign()`, `.groupby()`, `.agg()` patterns
- Use descriptive DataFrame variable names ending in `_df` (e.g., `competitions_df`, `pr_df`)
- Load Delta tables: `DeltaTable("path/to/table").to_pandas()`

### Plotly Visualizations
- Store all plotting functions in `plotting/main.py`
- Use `plotly.express` for simple charts, `plotly.graph_objects` for complex ones
- Apply `template="plotly_white"` for consistent styling
- Return figure objects, don't call `.show()` in library functions

### Marimo Notebooks
- Use `@app.cell` decorator for each cell
- Set `hide_code=True` for cells that should hide code in production
- Use `mo.ui` components for interactive elements (dropdowns, multiselect)
- Structure: imports → data loading → processing → visualization → UI

### Utility Functions
- Keep reusable utilities in `utils/utils.py` (mappings, transformations, metrics)
- Keep plotting functions in `plotting/main.py`
- Use helper mappings for data source column name translations

### Error Handling
- Suppress warnings in notebooks: `warnings.filterwarnings('ignore')`
- Handle missing data with `.fillna()` or `.dropna()` appropriately
- Use `.iloc[0]` cautiously; ensure data exists before accessing

### File Paths
- Use forward slashes in paths even on Windows (Python handles conversion)
- Use relative paths from project root (e.g., `data/lake/silver/competitions`)
- Store config mappings in `config/mappings/` as Excel or CSV files
