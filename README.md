# League Analysis App

A comprehensive marimo notebook application for analyzing league competitiveness and performance metrics across multiple football leagues.

## Features

- Within-league performance analysis
- AFC Champions League performance tracking
- Market value trends and comparisons
- Competitive balance assessment (Gini coefficient, HHI)
- Opta Power Rankings visualization
- Interactive charts and filters using Plotly

## Requirements

- Python 3.13+
- Dependencies managed via `uv` (see `pyproject.toml`)

## Local Development

### Install Dependencies

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

### Run the App

```bash
# Run in edit mode (interactive development)
marimo edit app.py

# Run as read-only app
marimo run app.py
```

The app will be available at `http://localhost:2718` by default.

## Docker Deployment

### Build and Run

```bash
# Build the Docker image
docker build -t league-analysis-app .

# Run the container
docker run -p 8080:8080 league-analysis-app

# Visit http://localhost:8080
```

### Docker Compose (Optional)

```bash
# Build and run with docker-compose
docker compose up --build

# Run in background
docker compose up -d

# View logs
docker compose logs -f

# Stop
docker compose down
```

## Project Structure

```
.
├── app.py                 # Main marimo notebook
├── custom.css            # Custom styling
├── utils/                # Utility functions
│   ├── utils.py         # Fuzzy matching, metrics, mappings
│   └── mappings.py      # Entity mapping helpers
├── plotting/             # Visualization functions
│   └── main.py          # Plotly chart functions
├── config/               # Configuration files
│   └── mappings/        # League, club, country mappings
├── data/                 # Data lake (Delta tables)
│   └── lake/silver/     # Silver layer data
└── assets/               # Static assets (images, logos)
```

## Data Sources

- **Opta Sports**: Power rankings, match statistics
- **Transfermarkt**: Market valuations, transfer data
- **Sportsmonks**: League and match data
- **AFC**: Confederation records

## Deployment Options

The containerized app can be deployed to:

- **Google Cloud Run**: Serverless, auto-scaling
- **AWS ECS/Fargate**: Container orchestration
- **Azure Container Apps**: Serverless containers
- **Railway**: Simple deployment platform
- **Fly.io**: Edge deployment
- **Render**: Easy PaaS deployment

## Health Endpoints

- `/health` or `/healthz` - Health check endpoint
- `/api/status` - Server status JSON

## License

[Add your license here]
