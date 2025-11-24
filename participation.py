import marimo

__generated_with = "0.17.7"
app = marimo.App(width="medium", css_file="custom.css",html_head_file="head.html",)


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    from deltalake import DeltaTable
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    import warnings

    warnings.filterwarnings("ignore")

    mo.nav_menu({
    "/": "Home",
    "/participation": "Participation Analysis",
    "/analysis": "Policy Impact Analysis",
     "/league-performance": "League Benchmarking",   
    })
    return DeltaTable, go, make_subplots, mo, np, pd, px


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # 📊 PLAYER PARTICIPATION ANALYSIS

    <div class="ptext">
    Comprehensive analysis of player participation patterns across AFC leagues, examining how different player groups contribute to team performance.<br><br>

    This notebook explores:<br>
    - <b>Age Group Distribution</b>: Youth (U23) development vs experienced player utilization<br>
    - <b>Nationality Balance</b>: National vs foreign player participation patterns<br>
    - <b>Position Analysis</b>: Minutes distribution across tactical positions<br>
    - <b>Temporal Evolution</b>: How participation patterns change over multiple seasons<br>
    - <b>Comparative Insights</b>: UAE Pro League benchmarked against regional peers<br><br>

    <b>Key Performance Indicators:</b><br>
    • Share of Minutes by Group<br>
    • Unique Players Utilized<br>
    • Starter vs Substitute Dynamics<br>
    • Average Minutes per Player<br>
    • Squad Rotation Patterns<br>
    </div>

    <br><hr style="border: 1px solid #e0e0e0; margin: 2em 0;"><br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 📂 DATA LOADING
    """)
    return


@app.cell
def _(DeltaTable, pd):
    # Load participation data from gold layer
    try:
        dt_df = DeltaTable("../data/lake/gold/sportsmonks/minutes_played")
        df_raw = dt_df.to_pandas()
        # FILTER OUT 2025/2026 SEASON
        df = df_raw[df_raw["season_name"] != "2025/2026"].copy()
        data_available = True
    except Exception as e:
        print(f"⚠️ Data not found: {e}")
        print("Run participation_etl.py first.")
        df = pd.DataFrame()
        data_available = False
    return data_available, df


@app.cell(hide_code=True)
def _(data_available, df, mo):
    if data_available:
        status_md = mo.md(f"""
        <div style="background-color: #f8f9fa; padding: 1.5em; border-radius: 8px; margin: 1em 0;">
        <b>Data Status:</b> ✅ Loaded successfully<br><br>

        - <b>Total Records:</b> {len(df):,}<br>
        - <b>Leagues:</b> {df["league_name"].nunique() if not df.empty else 0}<br>
        - <b>Seasons:</b> 2020/21 through 2024/25 (2025/26 excluded)<br>
        - <b>Players Tracked:</b> {df["player_id"].nunique() if not df.empty else 0:,}<br>
        - <b>Teams:</b> {df["team_name"].nunique() if not df.empty else 0}<br>
        </div>
        """)
    else:
        status_md = mo.md("""
        <div style="background-color: #fff3cd; padding: 1em; border-left: 4px solid #ffc107; margin: 1em 0;">
        <b>Data Status:</b> ❌ Not available - run participation_etl.py first
        </div>
        """)

    status_md
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><hr style="border: 1px solid #e0e0e0; margin: 2em 0;"><br>

    ## 🔧 CORE METRICS ENGINE
    """)
    return


@app.cell
def _(np, pd):
    def compute_group_metrics(
        df: pd.DataFrame,
        team_cols=["league_name", "season_name", "team_name"],
        dimension_cols=["age_group", "nat_status", "position_name"],
    ) -> pd.DataFrame:
        """
        Compute comprehensive participation metrics for any grouping combination.

        Parameters:
        -----------
        df : pd.DataFrame
            Full match participation dataset with player-level records
        team_cols : list
            Columns defining team groupings (e.g., league, season, team)
        dimension_cols : list
            Dimensions to analyze (e.g., age_group, nat_status, position)

        Returns:
        --------
        pd.DataFrame
            Aggregated metrics with one row per (team × dimensions) combination

        Metrics Computed:
        -----------------
        - total_minutes: Total minutes played by group
        - share_minutes_pct: Percentage of team's total minutes
        - players_used: Unique players in group
        - players_started: Unique players who started matches
        - avg_minutes_per_player: Average minutes per player
        - share_starters_minutes_pct: % of starter minutes
        """

        if df.empty:
            return pd.DataFrame()

        df = df.copy()

        # Define starters: formation_position <= 11
        df["is_starter"] = df["formation_position"].fillna(12).astype(int) <= 11

        metrics = []

        # Group by team level
        for team_key, team_group in df.groupby(team_cols):
            team_total_minutes = team_group["minutes"].sum()

            # Then group within team by dimensions
            for dim_key, dim_group in team_group.groupby(dimension_cols):
                total_minutes = dim_group["minutes"].sum()
                players_used = dim_group["player_id"].nunique()

                starters = dim_group[dim_group["is_starter"]]
                players_started = starters["player_id"].nunique()
                starters_minutes = starters["minutes"].sum()

                avg_minutes = total_minutes / players_used if players_used else np.nan

                # Build row
                row = {}

                # Add team identifiers
                for col, value in zip(team_cols, team_key):
                    row[col] = value

                # Add dimension identifiers
                for col, value in zip(dimension_cols, dim_key):
                    row[col] = value

                # Add computed metrics
                row.update(
                    {
                        "total_minutes": total_minutes,
                        "team_total_minutes": team_total_minutes,
                        "share_minutes_pct": (total_minutes / team_total_minutes * 100)
                        if team_total_minutes
                        else np.nan,
                        "players_used": players_used,
                        "players_started": players_started,
                        "share_players_started_pct": (
                            players_started / players_used * 100
                        )
                        if players_used
                        else np.nan,
                        "starters_minutes": starters_minutes,
                        "share_starters_minutes_pct": (
                            starters_minutes / team_total_minutes * 100
                        )
                        if team_total_minutes
                        else np.nan,
                        "avg_minutes_per_player": avg_minutes,
                    }
                )

                metrics.append(row)

        return pd.DataFrame(metrics)
    return (compute_group_metrics,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    # 🎛️ INTERACTIVE CONTROLS

    <div class="ptext">
    Select leagues, seasons, and dimensions to customize your analysis:
    </div>

    <br>
    """)
    return


@app.cell
def _(df, mo):
    # Create interactive UI selectors
    if not df.empty:
        available_leagues = sorted(df["league_name"].unique())
        available_seasons = sorted(df["season_name"].unique(), reverse=True)

        # Filter out 2025/2026 from season options
        available_seasons = [s for s in available_seasons if s != "2025/2026"]

        league_selector = mo.ui.multiselect(
            options=available_leagues,
            value=[
                "Pro League",
                "Uae League",
                "Stars League",
                "J1 League",
                "K League 1",
            ][
                : len(
                    [
                        l
                        for l in [
                            "Pro League",
                            "Saudi League",
                            "Stars League",
                            "J1 League",
                            "K League 1",
                        ]
                        if l in available_leagues
                    ]
                )
            ],
            label="Select Leagues",
        )

        season_selector = mo.ui.multiselect(
            options=available_seasons,
            value=available_seasons[:2]
            if len(available_seasons) >= 2
            else available_seasons,
            label="Select Seasons",
        )

        dimension_selector = mo.ui.dropdown(
            options=["age_group", "nat_status", "position_name"],
            value="nat_status",
            label="Primary Dimension",
        )
    else:
        league_selector = mo.ui.multiselect(
            options=[], value=[], label="Select Leagues"
        )
        season_selector = mo.ui.multiselect(
            options=[], value=[], label="Select Seasons"
        )
        dimension_selector = mo.ui.dropdown(
            options=[], value=None, label="Primary Dimension"
        )
    return dimension_selector, league_selector, season_selector


@app.cell
def _(dimension_selector, league_selector, mo, season_selector):
    mo.hstack([league_selector, season_selector, dimension_selector], justify="center")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    # 📈 SECTION 1: AGE GROUP ANALYSIS

    <div class="ptext">
    Understanding age distribution is crucial for assessing youth development pathways and squad composition strategies.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df, league_selector, pd, season_selector):
    # Compute age-based metrics
    if not df.empty and league_selector.value and season_selector.value:
        df_filtered = df[
            (df["league_name"].isin(league_selector.value))
            & (df["season_name"].isin(season_selector.value))
        ]

        df_age_metrics = compute_group_metrics(
            df_filtered,
            team_cols=["season_name", "league_name"],
            dimension_cols=["age_group"],
        )
    else:
        df_filtered = pd.DataFrame()
        df_age_metrics = pd.DataFrame()
    return df_age_metrics, df_filtered


@app.cell
def _(df_age_metrics, go, px):
    def plot_age_distribution_box(df):
        """Box plot showing age group minutes distribution across leagues"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available for selected filters",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        fig = px.box(
            df,
            x="league_name",
            y="share_minutes_pct",
            color="age_group",
            title="Minutes Distribution by Age Group Across Leagues",
            labels={
                "share_minutes_pct": "% of Total Minutes",
                "league_name": "League",
                "age_group": "Age Group",
            },
            template="plotly_white",
            color_discrete_sequence=px.colors.sequential.Blues_r,
        )

        fig.update_layout(
            boxmode="group",
            height=550,
            xaxis_tickangle=-45,
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            margin=dict(t=80, l=70, r=70, b=80, pad=10),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        return fig

    age_box_fig = plot_age_distribution_box(df_age_metrics)
    age_box_fig
    return


@app.cell(hide_code=True)
def _(df_age_metrics, mo):
    if not df_age_metrics.empty:
        # Calculate U23 statistics
        u23_data = df_age_metrics[df_age_metrics["age_group"] == "Under 23"]
        if not u23_data.empty:
            u23_avg = u23_data["share_minutes_pct"].mean()
            u23_max = u23_data.groupby("league_name")["share_minutes_pct"].mean().max()
            u23_max_league = (
                u23_data.groupby("league_name")["share_minutes_pct"].mean().idxmax()
            )

            age_summary_md = mo.md(f"""
            <div style="background-color: #f0f7ff; padding: 1.5em; border-left: 4px solid #1f77b4; margin: 1.5em 0; border-radius: 4px;">
            <b style="color: #213C76;">U23 Player Utilization Summary</b><br><br>

            • Average U23 minutes share: <b>{u23_avg:.1f}%</b><br>
            • Highest U23 utilization: <b>{u23_max_league}</b> ({u23_max:.1f}%)<br>
            • Metric indicates youth development investment and first-team opportunities<br><br>

            <i>Higher U23 participation suggests stronger youth integration and development pathways</i>
            </div>
            """)
        else:
            age_summary_md = mo.md("*U23 data not available in selection*")
    else:
        age_summary_md = mo.md("*Select leagues and seasons to view analysis*")

    age_summary_md
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><br>

    ## 🌍 SECTION 2: NATIONALITY STATUS ANALYSIS

    <div class="ptext">
    Examining the balance between national and foreign players reveals league regulations, development priorities, and competitive strategies.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df_filtered, pd):
    # Compute nationality-based metrics
    if not df_filtered.empty:
        df_nat_metrics = compute_group_metrics(
            df_filtered,
            team_cols=["season_name", "league_name"],
            dimension_cols=["nat_status"],
        )
    else:
        df_nat_metrics = pd.DataFrame()
    return (df_nat_metrics,)


@app.cell
def _(df_nat_metrics, go, px):
    def plot_nationality_stacked(df):
        """Stacked bar showing national vs foreign minutes by league"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available for selected filters",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Filter out 'Missing' if exists
        plot_df = df[df["nat_status"].isin(["National", "Foreign"])].copy()

        fig = px.bar(
            plot_df,
            x="league_name",
            y="share_minutes_pct",
            color="nat_status",
            barmode="stack",
            title="Share of Minutes by Nationality Status",
            labels={
                "share_minutes_pct": "% of Total Minutes",
                "league_name": "League",
                "nat_status": "Nationality Status",
            },
            template="plotly_white",
            color_discrete_map={"National": "#1f77b4", "Foreign": "#ff7f0e"},
        )

        fig.update_layout(
            height=500,
            xaxis_tickangle=-45,
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            margin=dict(t=80, l=70, r=70, b=80, pad=10),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        # Add 100% reference line
        fig.add_hline(
            y=100,
            line_dash="dot",
            line_color="gray",
            annotation_text="100%",
            annotation_position="right",
        )

        return fig

    nat_fig = plot_nationality_stacked(df_nat_metrics)
    nat_fig
    return


@app.cell(hide_code=True)
def _(df_nat_metrics, mo):
    if not df_nat_metrics.empty:
        # Calculate foreign player statistics
        foreign_data = df_nat_metrics[df_nat_metrics["nat_status"] == "Foreign"]
        national_data = df_nat_metrics[df_nat_metrics["nat_status"] == "National"]

        if not foreign_data.empty and not national_data.empty:
            foreign_avg = foreign_data["share_minutes_pct"].mean()
            national_avg = national_data["share_minutes_pct"].mean()

            # Find league with highest foreign minutes
            foreign_by_league = foreign_data.groupby("league_name")[
                "share_minutes_pct"
            ].mean()
            highest_foreign_league = foreign_by_league.idxmax()
            highest_foreign_pct = foreign_by_league.max()

            nat_summary_md = mo.md(f"""
            <div style="background-color: #fff4e6; padding: 1.5em; border-left: 4px solid #ff7f0e; margin: 1.5em 0; border-radius: 4px;">
            <b style="color: #213C76;">Nationality Distribution Summary</b><br><br>

            • Average foreign player minutes: <b>{foreign_avg:.1f}%</b><br>
            • Average national player minutes: <b>{national_avg:.1f}%</b><br>
            • Highest foreign utilization: <b>{highest_foreign_league}</b> ({highest_foreign_pct:.1f}%)<br><br>

            <i>Balance reflects league quota regulations, development policies, and competitive strategies</i>
            </div>
            """)
        else:
            nat_summary_md = mo.md("*Nationality data incomplete in selection*")
    else:
        nat_summary_md = mo.md("*Select leagues and seasons to view analysis*")

    nat_summary_md
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><br>

    ## ⚽ SECTION 3: POSITION ANALYSIS

    <div class="ptext">
    Position-specific minutes distribution reveals tactical formations, squad depth, and player specialization.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df_filtered, pd):
    # Compute position-based metrics
    if not df_filtered.empty:
        df_pos_metrics = compute_group_metrics(
            df_filtered,
            team_cols=["season_name", "league_name"],
            dimension_cols=["position_name"],
        )
    else:
        df_pos_metrics = pd.DataFrame()
    return (df_pos_metrics,)


@app.cell
def _(df_pos_metrics, go, px):
    def plot_position_average(df):
        """Bar chart showing average minutes by position"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available for selected filters",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Aggregate by position across leagues
        pos_avg = (
            df.groupby("position_name")
            .agg({"share_minutes_pct": "mean", "players_used": "mean"})
            .reset_index()
            .sort_values("share_minutes_pct", ascending=False)
        )

        fig = px.bar(
            pos_avg,
            x="position_name",
            y="share_minutes_pct",
            title="Average Minutes Share by Position",
            labels={
                "share_minutes_pct": "% of Total Minutes",
                "position_name": "Position",
            },
            template="plotly_white",
            color="share_minutes_pct",
            color_continuous_scale="Blues",
        )

        fig.update_layout(
            height=450,
            showlegend=False,
            xaxis_tickangle=-45,
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            margin=dict(t=80, l=70, r=70, b=80, pad=10),
        )

        return fig

    pos_fig = plot_position_average(df_pos_metrics)
    pos_fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><br>

    ## 📅 SECTION 4: TEMPORAL TRENDS

    <div class="ptext">
    Evolution of participation patterns over multiple seasons reveals policy impacts and strategic shifts.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df, league_selector, pd):
    # Compute time series data for selected leagues
    if not df.empty and league_selector.value:
        df_temporal = df[df["league_name"].isin(league_selector.value)]

        df_nat_temporal = compute_group_metrics(
            df_temporal,
            team_cols=["season_name", "league_name"],
            dimension_cols=["nat_status"],
        )

        df_age_temporal = compute_group_metrics(
            df_temporal,
            team_cols=["season_name", "league_name"],
            dimension_cols=["age_group"],
        )
    else:
        df_nat_temporal = pd.DataFrame()
        df_age_temporal = pd.DataFrame()
        df_temporal = pd.DataFrame()
    return df_age_temporal, df_nat_temporal


@app.cell
def _(df_nat_temporal, go, px):
    def plot_nationality_evolution(df, nat_status="National"):
        """Line chart showing nationality trend over seasons"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Filter for specific nationality status
        plot_df = df[df["nat_status"] == nat_status].copy()

        if plot_df.empty:
            return go.Figure().add_annotation(
                text=f"No {nat_status} player data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        fig = px.line(
            plot_df,
            x="season_name",
            y="share_minutes_pct",
            color="league_name",
            markers=True,
            title=f"{nat_status} Player Minutes Evolution Across Seasons",
            labels={
                "share_minutes_pct": "% of Total Minutes",
                "season_name": "Season",
                "league_name": "League",
            },
            template="plotly_white",
        )

        fig.update_layout(
            height=500,
            hovermode="x unified",
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            margin=dict(t=80, l=70, r=70, b=60, pad=10),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        fig.update_traces(line=dict(width=3), marker=dict(size=8))

        return fig

    nat_trend_fig = plot_nationality_evolution(df_nat_temporal, "National")
    nat_trend_fig
    return


@app.cell
def _(df_age_temporal, go, make_subplots):
    def plot_age_evolution_area(df):
        """Stacked area chart showing age group evolution"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Get unique leagues
        leagues = sorted(df["league_name"].unique())

        if len(leagues) == 0:
            return go.Figure().add_annotation(
                text="No league data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Create subplots for each league
        n_leagues = len(leagues)
        n_cols = min(2, n_leagues)
        n_rows = (n_leagues + n_cols - 1) // n_cols

        fig = make_subplots(
            rows=n_rows,
            cols=n_cols,
            subplot_titles=leagues,
            vertical_spacing=0.12,
            horizontal_spacing=0.1,
        )

        # Age group order and colors
        age_order = ["Under 23", "24–29", "30–34", "35+", "Unknown"]
        colors = ["#08519c", "#3182bd", "#6baed6", "#9ecae1", "#c6dbef"]

        for idx, league in enumerate(leagues):
            row = idx // n_cols + 1
            col = idx % n_cols + 1

            league_df = df[df["league_name"] == league].copy()

            # Pivot for stacked area
            pivot_df = league_df.pivot_table(
                index="season_name",
                columns="age_group",
                values="share_minutes_pct",
                aggfunc="mean",
            ).fillna(0)

            # Sort columns by age order
            available_ages = [age for age in age_order if age in pivot_df.columns]
            pivot_df = pivot_df[available_ages]

            # Add traces
            for i, age in enumerate(available_ages):
                fig.add_trace(
                    go.Scatter(
                        x=pivot_df.index,
                        y=pivot_df[age],
                        mode="lines",
                        name=age,
                        line=dict(width=0),
                        fillcolor=colors[i % len(colors)],
                        fill="tonexty" if i > 0 else "tozeroy",
                        stackgroup="one",
                        showlegend=(idx == 0),
                        legendgroup=age,
                    ),
                    row=row,
                    col=col,
                )

        fig.update_layout(
            title_text="Age Group Distribution Evolution by League",
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            height=350 * n_rows,
            template="plotly_white",
            hovermode="x unified",
            margin=dict(t=100, l=70, r=70, b=60, pad=10),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5
            ),
        )

        fig.update_xaxes(title_text="Season")
        fig.update_yaxes(title_text="% of Minutes")

        return fig

    age_area_fig = plot_age_evolution_area(df_age_temporal)
    age_area_fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><br>

    ## 🔄 SECTION 5: STARTER VS SUBSTITUTE PATTERNS

    <div class="ptext">
    Understanding starter vs substitute utilization reveals squad depth and rotation strategies.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df_filtered, pd):
    # Compute starter metrics
    if not df_filtered.empty:
        df_starter_metrics = compute_group_metrics(
            df_filtered,
            team_cols=["season_name", "league_name"],
            dimension_cols=["is_starter"],
        )

        # Add role labels
        df_starter_metrics["role"] = df_starter_metrics["is_starter"].map(
            {True: "Starter", False: "Substitute"}
        )
    else:
        df_starter_metrics = pd.DataFrame()
    return (df_starter_metrics,)


@app.cell
def _(df_starter_metrics, go, px):
    def plot_starter_sub_comparison(df):
        """Grouped bar comparing starter vs substitute minutes"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        fig = px.bar(
            df,
            x="league_name",
            y="share_minutes_pct",
            color="role",
            barmode="group",
            title="Starter vs Substitute Minutes Distribution",
            labels={
                "share_minutes_pct": "% of Total Minutes",
                "league_name": "League",
                "role": "Player Role",
            },
            template="plotly_white",
            color_discrete_map={"Starter": "#2ca02c", "Substitute": "#ff7f0e"},
        )

        fig.update_layout(
            height=500,
            xaxis_tickangle=-45,
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            margin=dict(t=80, l=70, r=70, b=80, pad=10),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
        )

        return fig

    starter_fig = plot_starter_sub_comparison(df_starter_metrics)
    starter_fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    # 🔍 SECTION 6: CROSS-DIMENSIONAL ANALYSIS

    <div class="ptext">
    Advanced multi-dimensional analysis combining age, nationality, and position factors.
    </div>

    <br>
    """)
    return


@app.cell
def _(compute_group_metrics, df_filtered, pd):
    # Compute multi-dimensional metrics
    if not df_filtered.empty:
        df_multi_dim = compute_group_metrics(
            df_filtered,
            team_cols=["season_name", "league_name"],
            dimension_cols=["age_group", "nat_status"],
        )
    else:
        df_multi_dim = pd.DataFrame()
    return (df_multi_dim,)


@app.cell
def _(df_multi_dim, go):
    def plot_age_nat_heatmap(df, league="Uae League"):
        """Heatmap showing age×nationality participation patterns"""

        if df.empty:
            return go.Figure().add_annotation(
                text="No data available",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Filter for specific league
        league_df = df[df["league_name"] == league].copy()

        if league_df.empty:
            return go.Figure().add_annotation(
                text=f"No data for {league}",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14),
            )

        # Pivot for heatmap
        pivot_df = league_df.pivot_table(
            index="age_group",
            columns="nat_status",
            values="share_minutes_pct",
            aggfunc="mean",
        )

        fig = go.Figure(
            data=go.Heatmap(
                z=pivot_df.values,
                x=pivot_df.columns,
                y=pivot_df.index,
                colorscale="Blues",
                text=pivot_df.values.round(1),
                texttemplate="%{text}%",
                textfont={"size": 12},
                colorbar=dict(title="% Minutes"),
            )
        )

        fig.update_layout(
            title=f"{league} - Age Group × Nationality Participation Heatmap",
            title_font=dict(size=18, family="HouschkaPro", color="#213C76"),
            xaxis_title="Nationality Status",
            yaxis_title="Age Group",
            height=450,
            template="plotly_white",
            margin=dict(t=80, l=70, r=70, b=60, pad=10),
        )

        return fig

    heatmap_fig = plot_age_nat_heatmap(df_multi_dim, "Uae League")
    heatmap_fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><br>

    ## 🔬 SECTION 7: COMPARATIVE ANALYSIS TOOLS

    <div class="ptext">
    Advanced comparison functions for league-to-league and season-to-season analysis.
    </div>

    <br>
    """)
    return


@app.cell
def _(pd):
    def compare_groups(
        metrics_df: pd.DataFrame,
        dimension_cols: list,
        metric_cols: list = None,
        mode: str = "league",
        group_a=None,
        group_b=None,
        season: str = None,
        league: str = None,
    ):
        """
        General comparison function for league-to-league or season-to-season analysis.

        Parameters:
        -----------
        metrics_df : pd.DataFrame
            Output from compute_group_metrics()
        dimension_cols : list
            Dimensions to compare (e.g., ["age_group", "nat_status"])
        metric_cols : list, optional
            Metrics to compare (auto-detected if None)
        mode : str
            "league" or "season"
        group_a, group_b : str, list, or "ALL"
            Groups to compare
        season : str
            Required for league comparison
        league : str
            Required for season comparison

        Returns:
        --------
        pd.DataFrame
            Comparison table with differences and percentage changes
        """

        if metrics_df.empty:
            return pd.DataFrame()

        # Auto-detect metric columns
        if metric_cols is None:
            metric_cols = [
                c
                for c in metrics_df.columns
                if c not in dimension_cols
                and c not in ["league_name", "season_name", "team_name"]
                and pd.api.types.is_numeric_dtype(metrics_df[c])
            ]

        # Normalize groups to lists
        def normalize_group(g, valid_values):
            if g == "ALL":
                return list(valid_values)
            if isinstance(g, list):
                return g
            return [g]

        # Mode: Compare leagues in same season
        if mode == "league":
            if not season:
                return pd.DataFrame()

            df = metrics_df[metrics_df["season_name"] == season].copy()
            valid = df["league_name"].unique()

            group_a = normalize_group(group_a, valid)
            group_b = normalize_group(group_b, valid)

            df_a = df[df["league_name"].isin(group_a)]
            df_b = df[df["league_name"].isin(group_b)]

        # Mode: Compare seasons in same league
        elif mode == "season":
            if not league:
                return pd.DataFrame()

            df = metrics_df[metrics_df["league_name"] == league].copy()
            valid = df["season_name"].unique()

            group_a = normalize_group(group_a, valid)
            group_b = normalize_group(group_b, valid)

            df_a = df[df["season_name"].isin(group_a)]
            df_b = df[df["season_name"].isin(group_b)]
        else:
            return pd.DataFrame()

        # Aggregate each group
        agg_a = (
            df_a.groupby(dimension_cols)[metric_cols]
            .mean()
            .reset_index()
            .rename(columns={m: f"{m}_A" for m in metric_cols})
        )
        agg_b = (
            df_b.groupby(dimension_cols)[metric_cols]
            .mean()
            .reset_index()
            .rename(columns={m: f"{m}_B" for m in metric_cols})
        )

        # Merge and compute differences
        merged = agg_a.merge(agg_b, on=dimension_cols, how="outer")

        for m in metric_cols:
            merged[f"{m}_diff"] = merged[f"{m}_B"] - merged[f"{m}_A"]
            merged[f"{m}_pct_diff"] = merged[f"{m}_diff"] / merged[f"{m}_A"] * 100

        return merged
    return (compare_groups,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### League Comparison Example

    <div class="ptext">
    Compare participation patterns between leagues in a selected season:
    </div>
    <br>
    """)
    return


@app.cell
def _(
    compare_groups,
    compute_group_metrics,
    df,
    league_selector,
    mo,
    season_selector,
):
    # Example comparison
    if not df.empty and league_selector.value and season_selector.value:
        if len(league_selector.value) >= 2 and len(season_selector.value) >= 1:
            comparison_result = compare_groups(
                metrics_df=compute_group_metrics(
                    df,
                    team_cols=["season_name", "league_name"],
                    dimension_cols=["nat_status"],
                ),
                dimension_cols=["nat_status"],
                mode="league",
                group_a=league_selector.value[0],
                group_b=league_selector.value[1],
                season=season_selector.value[0],
            )

            if not comparison_result.empty:
                comparison_table = mo.ui.table(
                    comparison_result,
                    label=f"Comparison: {league_selector.value[0]} vs {league_selector.value[1]} ({season_selector.value[0]})",
                )
            else:
                comparison_table = mo.md("*No comparison data available*")
        else:
            comparison_table = mo.md(
                "*Select at least 2 leagues and 1 season for comparison*"
            )
    else:
        comparison_table = mo.md("*Load data and select leagues/seasons*")

    comparison_table
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    # 📊 EXECUTIVE SUMMARY

    <div class="ptext">
    Key insights and strategic findings from the participation analysis.
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(df_age_metrics, df_nat_metrics, league_selector, mo, season_selector):
    if not df_age_metrics.empty and not df_nat_metrics.empty:
        # Calculate key statistics
        u23_data_sum = df_age_metrics[df_age_metrics["age_group"] == "Under 23"]
        foreign_data_sum = df_nat_metrics[df_nat_metrics["nat_status"] == "Foreign"]

        if not u23_data_sum.empty and not foreign_data_sum.empty:
            avg_u23 = u23_data_sum["share_minutes_pct"].mean()
            avg_foreign = foreign_data_sum["share_minutes_pct"].mean()

            selected_leagues_str = ", ".join(league_selector.value[:3]) + (
                "..." if len(league_selector.value) > 3 else ""
            )
            selected_seasons_str = ", ".join(season_selector.value[:2]) + (
                "..." if len(season_selector.value) > 2 else ""
            )

            summary_md = mo.md(f"""
            <div style="background-color: #213C76; color: white; padding: 2em; margin: 2em 0; border-radius: 8px;">
            <h3 style="margin-top: 0; color: white;">KEY FINDINGS</h3>
            </div>

            <div style="background-color: #ffffff; padding: 2em; margin: 1.5em 0; border: 2px solid #e0e0e0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">

            <b style="color: #213C76; font-size: 16px;">Data Coverage:</b><br>
            • Leagues analyzed: <b>{selected_leagues_str}</b><br>
            • Seasons covered: <b>{selected_seasons_str}</b><br>
            • Total observations: <b>{len(df_age_metrics):,}</b><br><br>

            <b style="color: #213C76; font-size: 16px;">Youth Development Metrics:</b><br>
            • U23 players average <b style="color: #1f77b4; font-size: 18px;">{avg_u23:.1f}%</b> of total minutes<br>
            • Indicates level of youth integration and development pathway strength<br>
            • Higher percentages suggest stronger commitment to youth development<br><br>

            <b style="color: #213C76; font-size: 16px;">Squad Composition:</b><br>
            • Foreign players average <b style="color: #ff7f0e; font-size: 18px;">{avg_foreign:.1f}%</b> of total minutes<br>
            • National players average <b style="color: #1f77b4; font-size: 18px;">{100 - avg_foreign:.1f}%</b> of total minutes<br>
            • Reflects league quota policies and competitive strategies<br><br>

            <b style="color: #213C76; font-size: 16px;">Strategic Implications:</b><br>
            1. <b>Youth Development:</b> Monitor U23 trends to assess development program effectiveness<br>
            2. <b>Regulatory Compliance:</b> Compare foreign utilization against league quotas<br>
            3. <b>Squad Depth:</b> Analyze position-specific patterns for tactical insights<br>
            4. <b>Temporal Monitoring:</b> Track seasonal evolution to identify policy impacts<br>
            5. <b>Competitive Benchmarking:</b> Compare against regional peers for context

            </div>
            """)
        else:
            summary_md = mo.md("*Summary statistics incomplete*")
    else:
        summary_md = mo.md("""
        <div style="background-color: #f8f9fa; padding: 2em; margin: 2em 0; border-radius: 8px;">

        <b>Select leagues and seasons above to generate executive summary</b><br><br>

        This notebook provides comprehensive tools for analyzing:<br>
        • Age group distribution and youth development effectiveness<br>
        • National vs foreign player balance and quota compliance<br>
        • Position-based utilization patterns and tactical approaches<br>
        • Temporal trends and evolutionary patterns<br>
        • Comparative analysis across leagues and seasons<br>
        </div>
        """)

    summary_md
    return


if __name__ == "__main__":
    app.run()
