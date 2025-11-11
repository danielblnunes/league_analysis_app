# Agent Guidelines for League Analysis App

## Build/Run Commands
- **Run app**: `marimo edit app.py` or `marimo run app.py`
- **Install dependencies**: `uv sync` (uses uv package manager)
- **Python version**: 3.13+ (see `.python-version`)
- **Docker build**: `docker build -t league-analysis-app .`
- **Docker run**: `docker run -p 8080:8080 league-analysis-app`

## Project Structure
- `app.py`: Main Marimo notebook application
- `utils/`: Utility functions (mappings, fuzzy matching, metrics calculations)
- `plotting/`: Plotly visualization functions
- `data/lake/silver/`: Delta Lake tables (competitions, lineups, matches, power_rankings, etc.)
- `config/mappings/`: Excel-based entity mappings (leagues, clubs, countries)

## Code Style
- **Imports**: Standard library → third-party → local modules. Group related imports.
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes, `camelCase` for DataFrame columns after transformation
- **Type hints**: Use type hints for function parameters (e.g., `def fuzzy_merge(df1, df2, key1, key2, threshold=80, limit=1)`)
- **Docstrings**: Minimal docstrings for complex functions explaining purpose
- **Data transformations**: Use pandas/numpy operations, avoid loops where possible
- **Column naming**: Transform using `utils.transform_names()` to maintain consistency (camel/snake/title)

## Key Patterns
- Delta Lake tables loaded via `DeltaTable(path).to_pandas()`
- Fuzzy matching for entity resolution using `rapidfuzz` 
- Mapping data between sources (Opta, Transfermarkt, Sportsmonks) via `utils.get_mapped_entity()`
- Plotly for all visualizations with consistent theming
- Marimo UI components (`mo.ui.dropdown`, `mo.ui.multiselect`) for interactivity

## Deployment
- Containerized deployment via Docker (see `Dockerfile`)
- Use `uv` for fast dependency installation in container
- App runs on port 8080 in production, 2718 in development
- Health checks available at `/health` and `/healthz`
