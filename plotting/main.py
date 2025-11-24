import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List
import marimo as mo
import numpy as np

import utils.utils as utils


logo_urls = {
    "Primeira Liga": "https://cdn.sportmonks.com/images/soccer/leagues/14/462.png",
    "Stars League": "https://cdn.sportmonks.com/images/soccer/leagues/10/938.png",
    "Saudi League": "https://cdn.sportmonks.com/images/soccer/leagues/16/944.png",
    "Pro League": "assets/images/logos/Icon - positive@4x.png",
    "J1 League": "https://cdn.sportmonks.com/images/soccer/leagues/8/968.png",
    "K League 1": "https://cdn.sportmonks.com/images/soccer/leagues/10/1034.png",
}


# transfermarkt
def over_under_performance_plot(
    filtered_combined_df, x_col="Market_Value_Rank", y_col="Rank", diff_col="Diff_Ranks"
):
    fig = px.scatter(
        filtered_combined_df,
        x=x_col,
        y=y_col,
        color=diff_col,
        text="Club_x",
        color_continuous_scale="RdYlGn",  # green = overperforming, red = underperforming
        # title="Club Performance vs Market Value (Overperforming vs Underperforming)",
    )

    # Add a diagonal line showing the 'expected performance' line (same rank)
    fig.add_shape(
        type="line",
        x0=filtered_combined_df[x_col].min(),
        y0=filtered_combined_df[x_col].min(),
        x1=filtered_combined_df[x_col].max(),
        y1=filtered_combined_df[x_col].max(),
        line=dict(color="black", dash="dash"),
    )

    fig.update_traces(textposition="top center")

    fig.update_layout(
        xaxis_title="Market Value Rank (1 = Highest Market Value)",
        yaxis_title="League Rank (1 = Best Performance)",
        coloraxis_colorbar=dict(title="Diff Rank"),
        template="plotly_white",
        margin=dict(t=0, l=50, r=50, b=50),
    )

    fig.update_traces(
        textposition="top left",  # position relative to marker
        textfont=dict(size=12, color="black"),  # label font style
        marker=dict(size=12, line=dict(width=1, color="grey")),  # marker style
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Market Value Rank: %{x}<br>"
            "League Rank: %{y}<br>"
            "Rank Difference: %{customdata[1]}<br>"
            "<extra></extra>"
        ),
        customdata=filtered_combined_df[["Club_x", diff_col]].values, 
    )

   
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(autorange="reversed")

    return fig


def over_under_performance_highlight(club_combined_df, selected_club, clubs_mapping):

    # Remove last season
    club_combined_df = club_combined_df[
        club_combined_df.Season.isin(sorted(club_combined_df.Season.unique())[:-1])
    ]

    # Create sortable numeric year
    club_combined_df["Season_Year"] = (
        club_combined_df["Season"].astype(str).str.split("/").str[0].astype(int)
    )

    # Sort
    club_combined_df_sorted = club_combined_df.sort_values(["Club_x", "Season_Year"])

    mapped_club = utils.get_mapped_entity(
        clubs_mapping,
        entity=selected_club,
        source_from="transfermarkt",
        source_to="standard",
        col_name="name",
        col_type="club",
    )

    highlight_color = utils.get_club_color(clubs_mapping, entity_name=mapped_club)

    fig3 = go.Figure()

    grey_color = "#D3D3D3"

    # --- Add lines ---
    for club, df_club in club_combined_df_sorted.groupby("Club_x"):
        is_selected = club == selected_club

        color_for_trace = highlight_color if is_selected else grey_color

        fig3.add_trace(
            go.Scatter(
                x=df_club["Season_Year"],
                y=df_club["Diff_Ranks"],
                mode="lines+markers",
                name=club,
                line=dict(
                    color=color_for_trace,
                    width=4 if is_selected else 1.5,
                ),
                marker=dict(
                    color=color_for_trace,
                    size=8 if is_selected else 5,
                ),
                opacity=1.0 if is_selected else 0.5,

                # --- Custom Hover ---
                customdata=np.stack(
                    [
                        df_club["Club_x"],     # 0
                        df_club["Season"],     # 1
                        df_club["Diff_Ranks"], # 2
                    ],
                    axis=1
                ),

                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Season: %{customdata[1]}<br>"
                    "Rank Difference: %{customdata[2]:+.0f}<br>"
                    "<extra></extra>"
                ),

                # --- Dynamically color tooltip background to match line ---
                hoverlabel=dict(
                    bgcolor=color_for_trace,     
                    font_color="white",
                    bordercolor="black"
                ),
            )
        )

    # --- Reference line ---
    fig3.add_hline(y=0, line=dict(color="black", dash="dot"))

    # --- Final layout ---
    fig3.update_layout(
        template="plotly_white",
        yaxis_title="Diff Rank (Positive = Overperforming)",
        xaxis_title=None,
        showlegend=False,
        margin=dict(t=0, l=50, r=50, b=50),
    )

    # === 👇 FORCE SEASON LABELS ON X-AXIS (IMPORTANT) ===
    season_years = sorted(club_combined_df["Season_Year"].unique())
    season_labels = (
        club_combined_df.drop_duplicates("Season_Year")
        .sort_values("Season_Year")["Season"]
        .tolist()
    )

    fig3.update_xaxes(
        tickmode="array",
        tickvals=season_years,
        ticktext=season_labels,
    )

    return fig3



def plot_competition_country_bars_highlight_line(
    df: pd.DataFrame,
    countries_selected: List,
    competition: str,
    country_mappings: pd.DataFrame,
    value_col: str = "appearances",
    highlight_country: str = None,
    add_line: bool = True,
    season_gap: float = 1.5,  # 👈 spacing between season clusters
):
    """
    Grouped bars per country per season for a given competition,
    optionally highlighting one country and adding a connecting line.
    """

    assert value_col in [
        "appearances",
        "nr_teams",
        "points",
        "avg_per_stage_points_per_team",
        "avg_appearances_per_team",
    ], "value_col must be one of ['appearances', 'nr_teams', 'points']"

    country_color_map = utils.get_country_color_map(country_mappings, "sportsmonks")

    # --- Filter data ---
    df_filtered = df[
        (df["competition_name"] == competition)
        & (df["country"].isin(countries_selected))
        & (df.season_name.isin(sorted(df.season_name.unique())[:-1]))
    ].copy()

    # Ensure ordered categorical seasons
    df_filtered["season_name"] = pd.Categorical(
        df_filtered["season_name"],
        categories=sorted(df_filtered["season_name"].unique()),
        ordered=True,
    )

    # Base numeric positions for seasons with spacing factor
    df_filtered["x_pos"] = (
        df_filtered["season_name"].cat.codes.astype(float) * season_gap
    )

    # --- Compute per-country offsets for grouping ---
    countries_in_plot = list(df_filtered["country"].unique())
    n_countries = len(countries_in_plot)
    bar_width = 0.8 / n_countries

    offsets = {
        c: i * bar_width - (n_countries - 1) * bar_width / 2
        for i, c in enumerate(countries_in_plot)
    }

    df_filtered["x_offset"] = df_filtered["country"].map(offsets)
    df_filtered["x_final"] = df_filtered["x_pos"] + df_filtered["x_offset"]

    # --- Build bars manually ---
    fig = go.Figure()

    for country in countries_in_plot:
        df_c = df_filtered[df_filtered["country"] == country]
        # color = px.colors.qualitative.Set2[countries_in_plot.index(country) % 8]
        color = country_color_map.get(country, "#fff")

        # Logic: if a highlight exists, grey out others
        if highlight_country:
            opacity = 1.0 if country == highlight_country else 0.5
            marker_color = color if country == highlight_country else "lightgrey"
        else:
            opacity = 1.0
            marker_color = color

        fig.add_trace(
            go.Bar(
                x=df_c["x_final"],
                y=df_c[value_col],
                name=country,
                text=df_c[value_col],
                width=bar_width,
                marker_color=marker_color,
                opacity=opacity,

                # --- Custom hover ---
                customdata=np.stack(
                    [
                        df_c["country"],        # 0
                        df_c["season_name"],    # 1
                        df_c[value_col],        # 2
                    ],
                    axis=1,
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Season: %{customdata[1]}<br>"
                    f"{value_col.replace('_',' ').title()}: " + "%{customdata[2]:,.0f}<br>"
                    "<extra></extra>"
                ),
            )
        )

    # --- Add line for highlighted country ---
    if add_line and highlight_country:
        df_h = df_filtered[df_filtered["country"] == highlight_country].sort_values(
            "season_name"
        )
        # color = px.colors.qualitative.Set2[countries_in_plot.index(highlight_country) % 8]
        color = country_color_map.get(country, "#fff")

        fig.add_trace(
            go.Scatter(
                x=df_h["x_final"],
                y=df_h[value_col],
                mode="lines+markers",
                name=f"{highlight_country} trend",
                line=dict(color=color, width=3),
                marker=dict(color=color, size=8),
                showlegend=False,

                # --- Custom hover ---
                customdata=np.stack(
                    [
                        df_h["country"],        # 0
                        df_h["season_name"],    # 1
                        df_h[value_col],        # 2
                    ],
                    axis=1,
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Season: %{customdata[1]}<br>"
                    f"{value_col.replace('_',' ').title()}: " + "%{customdata[2]:,.0f}<br>"
                    "<extra></extra>"
                ),
            )
        )

    # --- Layout polish ---
    season_labels = list(df_filtered["season_name"].cat.categories)
    tickvals = [i * season_gap for i in range(len(season_labels))]

    fig.update_layout(
        template="plotly_white",
        # title=f"{competition} — {value_col.replace('_', ' ').title()} per Country per Season",
        title=None,
        xaxis=dict(
            tickmode="array",
            tickvals=tickvals,
            ticktext=season_labels,
            title="Season",
        ),
        yaxis_title=value_col.replace("_", " ").title(),
        legend_title="Country",
        bargap=0.25,
        bargroupgap=0.5,
        margin=dict(t=0, l=50, r=50, b=50),
    )

    return fig


def plot_leagues_market_value(
    df: pd.DataFrame,
    leagues_mapping: pd.DataFrame,
    league_selections: List = [],
    highlight_league: str = None,
    agg: str = "Total",
):
    source = "opta"

    leagues_color_map = utils.get_league_color_map(leagues_mapping, source)
    leagues_name_map = utils.get_mapping_dict(
        leagues_mapping, "transfermarkt", source, "league", "name"
    )

    if league_selections:
        df = df[df.League.isin(league_selections)]

        df["League"] = df["League"].replace(leagues_name_map)

    df = df.rename(columns={"total_market_value":"Total Market Value", "average_market_value":"Average Market Value"})

    assert agg.lower() in ["total", "average"], (
        "value_col must be one of ['total','average']"
    )
    # Sort by date for correct line continuity
    if agg.lower() == "total":
        y_value = "Total Market Value"
    else:
        y_value = "Average Market Value"

    df = df.sort_values("Season")

    # Base Plot
    fig = px.line(
        df,
        x="Season",
        y=y_value,
        color="League",
        markers=True,
        hover_data=["League", "Season", y_value],
        # color_discrete_sequence=px.colors.qualitative.Set2,
        color_discrete_map=leagues_color_map,
    )

    # --- FIX HOVER: assign per-trace correct customdata ---
    for trace in fig.data:
        # league name before legend renaming
        league_clean = trace.name.split(" - ")[0]

        df_trace = df[df["League"] == league_clean]


        formatted_values = df_trace[y_value].apply(human_format)

        trace.customdata = np.stack([
            df_trace["League"],
            formatted_values
        ], axis=1)

        

        trace.hovertemplate = (
            "<b>%{customdata[0]}</b><br>"
            " %{customdata[1]}<br>"
            "<extra></extra>"
        )

    # Reverse Y-axis (rank 1 at top)
    # fig.update_yaxes(autorange="reversed")

    # 🔹 Highlight selected league
    if highlight_league:
        for trace in fig.data:
            if trace.name == highlight_league:
                trace.update(line=dict(width=4), marker=dict(size=10), opacity=1.0)
            else:
                trace.update(
                    line=dict(width=1.5, color="lightgrey"),
                    marker=dict(size=6, color="lightgrey"),
                    opacity=0.4,
                )

    # 🔹 Determine latest rank for each competition
    latest_ranks = (
        df.sort_values("Season")
        .groupby("League")
        .last()[y_value]
        .sort_values(ascending=False)
    )

    # 🔹 Reorder traces and rename legend entries with rank prefixes
    ordered_traces = []
    for comp, rank in latest_ranks.items():
        for trace in fig.data:
            if trace.name == comp:
                formatted_value = human_format(rank)
                trace.name = f"{comp} - {formatted_value}"
                # trace.name = f"{comp} - {rank:,.0f}"
                ordered_traces.append(trace)
                break
    fig.data = tuple(ordered_traces)

    # 🔹 Layout polish
    fig.update_layout(
        template="plotly_white",
        yaxis_title="Market Value",
        xaxis_title=None,
        hovermode="closest",
        legend_title=f"{y_value.replace('_', ' ').title()}",
        legend=dict(
            traceorder="normal",  # keep custom order
            orientation="v",  # vertical
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,  # push to right of plot
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="lightgray",
            borderwidth=1,
        ),
        title_font=dict(size=18),
        margin=dict(t=0, l=10, r=200, b=50),
    )

    fig.update_yaxes(
        title="Market Value",
    )
    return fig


def human_format(num, symbol="€"):
    """Format a number as human-readable currency, e.g. €1.2B."""
    if num >= 1e9:
        return f"{symbol}{num / 1e9:.1f} B"
    elif num >= 1e6:
        return f"{symbol}{num / 1e6:.0f} M"
    elif num >= 1e3:
        return f"{symbol}{num / 1e3:.0f} K"
    else:
        return f"{symbol}{num:.0f}"


def plot_competitive_measures(
    df: pd.DataFrame,
    leagues_mapping,
    league_selections: List = [],
    season_selections: List = [],
    highlight_league: str = None,
    measure: str = "Gini Points",
):
    source = "opta"

    leagues_color_map = utils.get_league_color_map(leagues_mapping, source)
    leagues_name_map = utils.get_mapping_dict(
        leagues_mapping, "transfermarkt", source, "league", "name"
    )

    if league_selections:
        df = df[df.League.isin(league_selections)]
        df["League"] = df["League"].replace(leagues_name_map)

    if season_selections:
        df = df[df.Season.isin(season_selections)]

    assert measure in ["Gini Points", "Gini Value", "HHI Points", "HHI Value"], (
        "value_col must be one of ['Gini', 'HHI']"
    )
    # Sort by date for correct line continuity
    if measure == "Gini Value":
        y_value = "gini_value"
    elif measure == "Gini Points":
        y_value = "gini_points"

    elif measure == "HHI Value":
        y_value = "hhi_value"
    elif measure == "HHI Points":
        y_value = "hhi_points"

    df = df.sort_values("Season")

    # Base Plot
    fig = px.line(
        df,
        x="Season",
        y=y_value,
        color="League",
        markers=True,
        hover_data=["League", "Season", y_value],
        color_discrete_map=leagues_color_map,
        # color_discrete_sequence=px.colors.qualitative.Set2,
    )

    for trace in fig.data:
        league_clean = trace.name  # this matches df before legend renaming

        # Filter only the rows that belong to this trace
        df_trace = df[df["League"] == league_clean]

        # Add League + raw numeric value
        trace.customdata = np.stack(
            [df_trace["League"], df_trace[y_value]], axis=1
        )

        # Custom hover
        trace.hovertemplate = (
            "<b>%{customdata[0]}</b><br>"
            "Season: %{x}<br>"
            f"{measure}: " + "%{customdata[1]:,.4f}<br>"
            "<extra></extra>"
        )


    # Reverse Y-axis (rank 1 at top)
    # fig.update_yaxes(autorange="reversed")

    # 🔹 Highlight selected league
    if highlight_league:
        for trace in fig.data:
            if trace.name == highlight_league:
                trace.update(line=dict(width=4), marker=dict(size=10), opacity=1.0)
            else:
                trace.update(
                    line=dict(width=1.5, color="lightgrey"),
                    marker=dict(size=6, color="lightgrey"),
                    opacity=0.4,
                )

    # 🔹 Determine latest rank for each competition
    latest_ranks = (
        df.sort_values("Season")
        .groupby("League")
        .last()[y_value]
        .sort_values(ascending=False)
    )

    # 🔹 Reorder traces and rename legend entries with rank prefixes
    ordered_traces = []
    counter = 1
    for comp, rank in latest_ranks.items():
        for trace in fig.data:
            if trace.name == comp:
                formatted_value = human_format(rank)
                trace.name = f"{counter}. {comp} - {rank}"
                # trace.name = f"{comp} - {rank:,.0f}"
                ordered_traces.append(trace)
                counter = counter + 1
                break
    fig.data = tuple(ordered_traces)

    # 🔹 Layout polish
    fig.update_layout(
        template="plotly_white",
        yaxis_title=measure,
        xaxis_title=None,
        hovermode="closest",
        legend_title=f"{measure}",
        legend=dict(
            traceorder="normal",  # keep custom order
            orientation="v",  # vertical
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,  # push to right of plot
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="lightgray",
            borderwidth=1,
        ),
        title_font=dict(size=18),
        margin=dict(t=0, l=10, r=200, b=50),
    )
    fig.update_xaxes(type="category")
    return fig


def competitive_balance_plot(
    df,
    league_selections,
    season_selections,
    highlight_league,
    measure,
    uaepl_logo,
    leagues_mapping,
):
    gini_points_plot = plot_competitive_measures(
        df,
        leagues_mapping,
        league_selections=league_selections.value,
        season_selections=season_selections.value,
        highlight_league=highlight_league.value,
        measure=measure.value,
    )

    measure_dropdown = measure
    measure = measure.value

    if (measure.split(" ")[0] == "Gini") & (measure.split(" ")[1] == "Points"):
        subtitle_part = "POINTS INEQUALITY"
    elif (measure.split(" ")[0] == "Gini") & (measure.split(" ")[1] == "Value"):
        subtitle_part = "MARKET VALUE INEQUALITY"
    elif (measure.split(" ")[0] == "HHI") & (measure.split(" ")[1] == "Points"):
        subtitle_part = "POINTS CONCENTRATION"
    elif (measure.split(" ")[0] == "HHI") & (measure.split(" ")[1] == "Value"):
        subtitle_part = "MARKET VALUE CONCENTRATION"

    logo_uaepl = mo.hstack(
        [
            uaepl_logo,
        ],
        align="center",
        justify="center",
    )

    title_competitive = mo.md(
        f"""<span class="custom-font">COMPETITIVE BALANCE ACROSS SEASONS</span>"""
    )

    subtitle_competitive = mo.md(
        f"""<span class="subtitle-font">{subtitle_part} FOR BENCHMARKING LEAGUES</span>"""
    )

    filters = mo.vstack(
        [
            mo.hstack(
                [
                    league_selections,
                    season_selections,
                    highlight_league,
                    measure_dropdown,
                ],
                justify="center",
            ),
            mo.vstack(
                [
                    mo.hstack(
                        [
                            mo.vstack(
                                [title_competitive, subtitle_competitive],
                                gap=-1,
                                align="start",
                                justify="center",
                            ),
                            logo_uaepl,
                        ],
                        align="center",
                        gap=8,
                    ),
                    gini_points_plot,
                ]
            ),
        ]
    )

    return filters


def plot_gini_hhi_quadrants(
    df: pd.DataFrame,
    leagues_mapping,
    leagues_selection: List = [],
    seasons_selection: List = [],
    
    measure="Points",
):
    source = "opta"

    leagues_color_map = utils.get_league_color_map(leagues_mapping, source)
    leagues_name_map = utils.get_mapping_dict(
        leagues_mapping, "transfermarkt", source, "league", "name"
    )

    if leagues_selection.value:
        df = df[df.League.isin(leagues_selection.value)]

        df["League"] = df["League"].replace(leagues_name_map)

    if seasons_selection.value:
        df = df[df.Season == seasons_selection.value]

    if measure == "Points":
        gini = "gini_points"
        hhi = "hhi_points"
    if measure == "Value":
        gini = "gini_value"
        hhi = "hhi_value"

    # 1️⃣ Compute league averages
    df_avg = df.groupby("League", as_index=False)[[gini, hhi]].mean()

    # 2️⃣ Compute mean values for quadrant lines
    mean_gini = df_avg[gini].mean()
    mean_hhi = df_avg[hhi].mean()

    # 4️⃣ Create figure
    fig = go.Figure()

    # 5️⃣ Add background quadrants (use domain to guarantee fill)
    x_min, x_max = 0, df[gini].max() * 1.1
    y_min, y_max = 0, df[hhi].max() * 1.15

    # 5️⃣ Add background quadrants (shaded areas)
    fig.add_shape(
        type="rect",
        x0=x_min,
        x1=mean_gini,
        y0=y_min,
        y1=mean_hhi,
        fillcolor="rgba(152,251,152,0.15)",
        line_width=0,
    )  # blue
    fig.add_shape(
        type="rect",
        x0=mean_gini,
        x1=x_max,
        y0=y_min,
        y1=mean_hhi,
        fillcolor="rgba(255,228,181,0.15)",
        line_width=0,
    )
    fig.add_shape(
        type="rect",
        x0=x_min,
        x1=mean_gini,
        y0=mean_hhi,
        y1=y_max,
        fillcolor="rgba(173,216,230,0.15)",
        line_width=0,
    )  # green
    fig.add_shape(
        type="rect",
        x0=mean_gini,
        x1=x_max,
        y0=mean_hhi,
        y1=y_max,
        fillcolor="rgba(250,128,114,0.15)",
        line_width=0,
    )

    # 6️⃣ Add quadrant reference lines
    fig.add_shape(
        type="line",
        x0=mean_gini,
        x1=mean_gini,
        y0=y_min,
        y1=y_max,
        line=dict(color="grey", dash="dash"),
    )
    fig.add_shape(
        type="line",
        x0=x_min,
        x1=x_max,
        y0=mean_hhi,
        y1=mean_hhi,
        line=dict(color="grey", dash="dash"),
    )

    # 7️⃣ Plot points per league with consistent colors
    for _, row in df_avg.iterrows():
        league = row["League"]
        color = leagues_color_map.get(league, "#333333")  # fallback color
        size = 12 if league == "Pro League" else 12
        opacity = 1.0 if league == "Pro League" else 0.9
        symbol = "diamond" if league == "Pro League" else "circle"

        fig.add_trace(
            go.Scatter(
                x=[row[gini]],
                y=[row[hhi]],
                mode="markers+text",
                text=[league],
                textposition="top center",
                marker=dict(
                    size=size,
                    color=color,
                    line=dict(width=1, color="white"),
                    opacity=opacity,
                    symbol=symbol
                ),
                name=league,
                customdata=[[row[gini], row[hhi]]],  # <-- add both values
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    + f"Gini - {measure}: " + "%{customdata[0]:,.3f}<br>"
                    + f"HHI - {measure}: " + "%{customdata[1]:,.3f}<br>"
                    "<extra></extra>"
        ),
            )
        )

    # 8️⃣ Axis ranges — ensures fills extend fully
    fig.update_xaxes(range=[x_min, x_max])
    fig.update_yaxes(range=[y_min, y_max])

    # 9️⃣ Layout & axis formatting
    fig.update_layout(
        template="plotly_white",
        # title=dict(text="League Competitive Balance — Gini vs HHI", x=0.5, font=dict(size=18)),
        xaxis=dict(
            title="Gini Coefficient (Inequality)", tickformat=".3f", showgrid=True
        ),
        yaxis=dict(title="HHI (Concentration)", tickformat=".3f", showgrid=True),
        hovermode="closest",
        legend=dict(
            title="Leagues",
            orientation="v",
            x=1.05,
            y=1,
            bgcolor="rgba(255,255,255,0.8)",
        ),
        margin=dict(l=80, r=150, t=10, b=50),
    )

    # 🔟 Translucent quadrant labels (use domain-relative placement)
    labels = [
        ("Lower Inequality<br>Lower Concentration", 0.00, 0.0),
        ("Higher Inequality<br>Lower Concentration", 1, 0.0),
        ("Lower Inequality<br>Higher Concentration", 0.0, 1),
        ("Higher Inequality<br>Higher Concentration", 1, 1),
    ]

    for text, x_pos, y_pos in labels:
        fig.add_annotation(
            xref="x domain",
            yref="y domain",
            x=x_pos,
            y=y_pos,
            text=text,
            showarrow=False,
            font=dict(size=12, color="rgba(0,0,0,0.25)"),  # 👈 semi-transparent label
        )

    return fig


def plot_global_league_rankings(
    df: pd.DataFrame,
    leagues_mapping,
    countries: List = [],
    leagues: List = [],
    highlight_league: str = None,
):
    source = "opta"

    leagues_color_map = utils.get_league_color_map(leagues_mapping, source)
    leagues_name_map = utils.get_mapping_dict(
        leagues_mapping, "transfermarkt", source, "league", "name"
    )

    df = df[(df.country.isin(countries)) & (df.competitionName.isin(leagues))]

    df["competitionName"] = df["competitionName"].replace(leagues_name_map)

    df = (
        df.groupby(
            [
                "confederationUuid",
                "leagueUuid",
                "countryUuid",
                "rankingDate",
                "competitionId",
                "competitionName",
                "country",
            ]
        )
        .agg({"leagueConfederationRank": "min", "leagueGlobalRank": "min"})
        .reset_index()
    )
    df["rankingDate"] = pd.to_datetime(df.rankingDate)

    # Sort by date for correct line continuity
    df = df.sort_values("rankingDate")

    # Base Plot
    fig = px.line(
        df,
        x="rankingDate",
        y="leagueGlobalRank",
        color="competitionName",
        markers=True,
        hover_data=["country", "leagueConfederationRank", "leagueGlobalRank"],
        # color_discrete_sequence=px.colors.qualitative.Set2,
        color_discrete_map=leagues_color_map,
    )
    for trace in fig.data:
        league_clean = trace.name  # this is the league name before renaming

        # filter df for rows belonging to this trace
        df_trace = df[df["competitionName"] == league_clean]

        # assemble customdata matrix
        trace.customdata = np.stack(
            [
                df_trace["country"],                          # 0
                df_trace["leagueConfederationRank"],          # 1
                df_trace["leagueGlobalRank"],                 # 2
                df_trace["rankingDate"].dt.strftime("%Y-%m-%d"),  # 3 formatted date
            ],
            axis=1
        )

        # safe string concatenation avoids f-string brace conflicts
        hovertemplate = (
            "<b>%{fullData.name}</b><br>"
            "Country: %{customdata[0]}<br>"
            "Confederation Rank: %{customdata[1]:,.0f}<br>"
            "Global Rank: %{customdata[2]:,.0f}<br>"
            "Date: %{customdata[3]}<br>"
            "<extra></extra>"
        )

        trace.hovertemplate = hovertemplate



    # Reverse Y-axis (rank 1 at top)
    fig.update_yaxes(autorange="reversed")

    # 🔹 Highlight selected league
    if highlight_league:
        for trace in fig.data:
            if trace.name == highlight_league:
                trace.update(line=dict(width=4), marker=dict(size=10), opacity=1.0)
            else:
                trace.update(
                    line=dict(width=1.5, color="lightgrey"),
                    marker=dict(size=6, color="lightgrey"),
                    opacity=0.4,
                )

    # 🔹 Determine latest rank for each competition
    latest_ranks = (
        df.sort_values("rankingDate")
        .groupby("competitionName")
        .last()["leagueGlobalRank"]
        .sort_values()
    )

    # 🔹 Reorder traces and rename legend entries with rank prefixes
    ordered_traces = []
    for comp, rank in latest_ranks.items():
        for trace in fig.data:
            if trace.name == comp:
                trace.name = f"{int(rank)}. {comp}"
                ordered_traces.append(trace)
                break
    fig.data = tuple(ordered_traces)

    # 🔹 Layout polish
    fig.update_layout(
        template="plotly_white",
        yaxis_title="League Global Rank (Lower = Better)",
        xaxis_title=None,
        hovermode="closest",
        legend_title="Latest Global Rank",
        legend=dict(
            traceorder="normal",  # keep custom order
            orientation="v",  # vertical
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,  # push to right of plot
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="lightgray",
            borderwidth=1,
        ),
        title_font=dict(size=18),
        margin=dict(t=0, l=10, r=200, b=50),
    )

    return fig


def plot_confederation_league_rankings(
    df: pd.DataFrame,
    leagues_mapping,
    countries: List = [],
    leagues: List = [],
    highlight_league: str = None,
    confederations: List = ["AFC"],
):
    source = "opta"

    leagues_color_map = utils.get_league_color_map(leagues_mapping, source)
    leagues_name_map = utils.get_mapping_dict(
        leagues_mapping, "transfermarkt", source, "league", "name"
    )

    df = df[(df.country.isin(countries)) & (df.competitionName.isin(leagues))]

    df["competitionName"] = df["competitionName"].replace(leagues_name_map)

    df = (
        df.groupby(
            [
                "confederationName",
                "leagueUuid",
                "countryUuid",
                "rankingDate",
                "competitionId",
                "competitionName",
                "country",
            ]
        )
        .agg({"leagueConfederationRank": "min", "leagueGlobalRank": "min"})
        .reset_index()
    )
    df["rankingDate"] = pd.to_datetime(df.rankingDate)

    df = df[df.confederationName.isin(confederations)]

    # Sort by date for correct line continuity
    df = df.sort_values("rankingDate")

    # Create the base Plotly Express figure
    fig = px.line(
        df,
        x="rankingDate",
        y="leagueConfederationRank",
        color="competitionName",
        markers=True,
        hover_data=["country", "leagueConfederationRank", "leagueGlobalRank"],
        # color_discrete_sequence=px.colors.qualitative.Set2,
        color_discrete_map=leagues_color_map,
    )

    for trace in fig.data:
        league_clean = trace.name  # before renaming later

        df_trace = df[df["competitionName"] == league_clean]

        trace.customdata = np.stack(
            [
                df_trace["country"],                   # 0
                df_trace["leagueConfederationRank"],   # 1
                df_trace["leagueGlobalRank"],          # 2
                df_trace["rankingDate"].dt.strftime("%Y-%m-%d"),  # 3
            ],
            axis=1
        )

        hovertemplate = (
            "<b>%{fullData.name}</b><br>"
            "Country: %{customdata[0]}<br>"
            "Confederation Rank: %{customdata[1]:,.0f}<br>"
            "Global Rank: %{customdata[2]:,.0f}<br>"
            "Date: %{customdata[3]}<br>"
            "<extra></extra>"
        )

        trace.hovertemplate = hovertemplate

    # Reverse Y-axis so rank 1 is at the top
    fig.update_yaxes(autorange="reversed")

    # 🔹 Highlight selected league
    if highlight_league:
        for trace in fig.data:
            league_name = trace.name
            if league_name == highlight_league:
                trace.update(line=dict(width=4), marker=dict(size=10), opacity=1.0)
            else:
                trace.update(
                    line=dict(width=1.5, color="lightgrey"),
                    marker=dict(size=6, color="lightgrey"),
                    opacity=0.4,
                )

    # 🔹 Determine latest rank for each competition
    latest_ranks = (
        df.sort_values("rankingDate")
        .groupby("competitionName")
        .last()["leagueConfederationRank"]
        .sort_values()
    )

    # 🔹 Reorder traces and rename them with rank prefix
    ordered_traces = []
    for i, (comp, rank) in enumerate(latest_ranks.items(), start=1):
        for trace in fig.data:
            if trace.name == comp:
                trace.name = f"{int(rank)}. {comp}"  # add rank prefix
                ordered_traces.append(trace)
                break
    fig.data = tuple(ordered_traces)

    # 🔹 Layout polish
    fig.update_layout(
        template="plotly_white",
        yaxis_title="League Confederation Rank (Lower = Better)",
        xaxis_title=None,
        hovermode="closest",
        legend_title="Latest Confederation Rank",
        legend=dict(
            traceorder="normal",  # respect the custom trace order
            orientation="v",  # vertical
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,  # move to the right
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="lightgray",
            borderwidth=1,
        ),
        title_font=dict(size=18),
        margin=dict(t=0, l=10, r=200, b=50),
    )

    return fig


def plot_club_rankings(
    df: pd.DataFrame,
    club_mappings: pd.DataFrame,
    countries: List = [],
    leagues: List = [],
    clubs_selected: List =[],
    highlight_club: str = None,
    type_ranking: str = "Global",
):
    source = "opta"

    # clubs_name_map = utils.get_mapping_dict(club_mappings, "opta", source, "club", "name")
    clubs_color_map = utils.get_club_color_map(club_mappings, source)

    # df["contestantClubName"]=df.contestantClubName.replace(clubs_name_map)

    if type_ranking == "Global":
        ranking = "currentGlobalRank"
        title_part = "Global"
    else:
        ranking = "currentConfederationRank"
        title_part = "Confederation"

    df = df[(df.country.isin(countries)) & (df.competitionName.isin(leagues))&(df.contestantClubName.isin(clubs_selected))]

    df = (
        df.groupby(
            [
                "confederationUuid",
                "leagueUuid",
                "countryUuid",
                "rankingDate",
                "competitionId",
                "competitionName",
                "country",
                "contestantClubName",
            ]
        )
        .agg({"currentConfederationRank": "min", "currentGlobalRank": "min"})
        .reset_index()
    )
    df["rankingDate"] = pd.to_datetime(df.rankingDate)

    # Sort by date for correct line continuity
    df = df.sort_values("rankingDate")

    # Base Plot
    fig = px.line(
        df,
        x="rankingDate",
        y=ranking,
        color="contestantClubName",
        markers=True,
        hover_data=["country", "currentConfederationRank", "currentGlobalRank"],
        color_discrete_map=clubs_color_map,
    )

    for trace in fig.data:

        club_name = trace.name  # before the rename to "3. Al Ain"

        # filter rows belonging to this club
        df_trace = df[df["contestantClubName"] == club_name]

        # build customdata (aligned row-per-point)
        trace.customdata = np.stack(
            [
                df_trace["contestantClubName"],                   # 0
                df_trace["country"],                               # 1
                df_trace["currentConfederationRank"],              # 2
                df_trace["currentGlobalRank"],                     # 3
                df_trace["rankingDate"].dt.strftime("%Y-%m-%d"),   # 4
            ],
            axis=1,
        )

        # tooltip
        trace.hovertemplate = (
            "<b>%{customdata[0]}</b><br>"
            "Country: %{customdata[1]}<br>"
            "Confederation Rank: %{customdata[2]:,.0f}<br>"
            "Global Rank: %{customdata[3]:,.0f}<br>"
            "Date: %{customdata[4]}<br>"
            "<extra></extra>"
        )

    # Reverse Y-axis (rank 1 at top)
    fig.update_yaxes(autorange="reversed")

    # 🔹 Highlight selected league
    if highlight_club:
        new_order = []
        highlighted_trace = None
        for trace in fig.data:
            if trace.name == highlight_club:
                trace.update(line=dict(width=4), marker=dict(size=10), opacity=1.0)
                highlighted_trace = trace
            else:
                trace.update(
                    line=dict(width=1.5, color="lightgrey"),
                    marker=dict(size=6, color="lightgrey"),
                    opacity=0.4,
                )
                new_order.append(trace)
        if highlighted_trace:
            new_order.append(highlighted_trace)
        fig.data = tuple(new_order)

    # 🔹 Determine latest rank for each competition
    latest_ranks = (
        df.sort_values("rankingDate")
        .groupby("contestantClubName")
        .last()[ranking]
        .sort_values()
    )

    # 🔹 Reorder traces and rename legend entries with rank prefixes
    ordered_traces = []
    for comp, rank in latest_ranks.items():
        for trace in fig.data:
            if trace.name == comp:
                trace.name = f"{int(rank)}. {comp}"
                ordered_traces.append(trace)
                break
    fig.data = tuple(ordered_traces)

    # 🔹 Layout polish
    fig.update_layout(
        template="plotly_white",
        yaxis_title=f"Club {title_part} Rank (Lower = Better)",
        xaxis_title=None,
        hovermode="closest",
        legend_title=f"Club {title_part} Rank",
        legend=dict(
            traceorder="normal",  # keep custom order
            orientation="v",  # vertical
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02,  # push to right of plot
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="lightgray",
            borderwidth=1,
        ),
        title_font=dict(size=18),
        margin=dict(t=0, l=10, r=200, b=50),
    )

    return fig


def plot_global_league_rankings_faceted(
    df: pd.DataFrame,
    countries: list = [],
    leagues: list = [],
    highlight_league: str = None,
):
    # Filter
    df = df[(df.country.isin(countries)) & (df.competitionName.isin(leagues))]

    # Aggregate
    df = (
        df.groupby(
            [
                "confederationUuid",
                "leagueUuid",
                "countryUuid",
                "rankingDate",
                "competitionId",
                "competitionName",
                "country",
            ]
        )
        .agg({"leagueConfederationRank": "min", "leagueGlobalRank": "min"})
        .reset_index()
    )

    df["rankingDate"] = pd.to_datetime(df.rankingDate)
    df = df.sort_values("rankingDate")

    # Base faceted plot
    fig = px.line(
        df,
        x="rankingDate",
        y="leagueGlobalRank",
        color="competitionName",
        facet_col="competitionName",
        facet_col_wrap=3,  # adjust number of columns
        markers=True,
        hover_data=["country", "leagueConfederationRank", "leagueGlobalRank"],
        color_discrete_sequence=px.colors.qualitative.Set2,
    )

    # Reverse y-axis for all facets
    fig.update_yaxes(autorange="reversed")

    # Remove redundant facet labels & clean layout
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    fig.update_layout(
        template="plotly_white",
        showlegend=False,  # one legend only
        height=600,
        title="",
        margin=dict(t=60, l=30, r=30, b=50),
    )

    # Optional highlight for one league
    if highlight_league:
        for trace in fig.data:
            if trace.name == highlight_league:
                trace.update(line=dict(width=4))
            else:
                trace.update(line=dict(width=1, color="lightgrey"))
 
    return fig


def plot_global_league_rankings_faceted_highlight(
    df: pd.DataFrame,
    leagues_mapping,
    countries: list = [],
    leagues: list = [],
    facet_wrap: int = 3,
    # 👈 new argument: {leagueName: logoURL}
):
    source = "opta"

    # clubs_name_map = utils.get_mapping_dict(club_mappings, "opta", source, "club", "name")
    league_colors = utils.get_league_color_map(leagues_mapping, source)
    logo_urls = utils.get_league_logo_map(leagues_mapping, source)

    # df["contestantClubName"]=df.contestantClubName.replace(clubs_name_map)

    # --- 1️⃣ Filter & aggregate ---
    df = df[(df.country.isin(countries)) & (df.competitionName.isin(leagues))]
    df = (
        df.groupby(
            [
                "confederationUuid",
                "leagueUuid",
                "countryUuid",
                "rankingDate",
                "competitionId",
                "competitionName",
                "country",
            ]
        )
        .agg({"leagueConfederationRank": "min", "leagueGlobalRank": "min"})
        .reset_index()
    )
    df["rankingDate"] = pd.to_datetime(df["rankingDate"])
    df = df.sort_values("rankingDate")

    # --- 2️⃣ Compute latest rank per league for ordering ---
    latest_rank = (
        df.sort_values("rankingDate")
        .groupby("competitionName")
        .last()["leagueGlobalRank"]
        .sort_values()
    )
    ordered_leagues = latest_rank.index.tolist()

    # --- 3️⃣ Default color palette ---
    if league_colors is None:
        palette = px.colors.qualitative.Set2
        league_colors = {
            lg: palette[i % len(palette)] for i, lg in enumerate(ordered_leagues)
        }

    # --- 4️⃣ Build cross-facet dataframe ---
    dfs = []
    for facet_league in ordered_leagues:
        temp = df.copy()
        temp["facetLeague"] = facet_league
        temp["is_highlight"] = temp["competitionName"] == facet_league
        temp["color"] = temp["competitionName"].map(league_colors)
        temp.loc[~temp["is_highlight"], "color"] = "#D3D3D3"
        dfs.append(temp)

    df_facet = pd.concat(dfs, ignore_index=True)
    df_facet["facetLeague"] = pd.Categorical(
        df_facet["facetLeague"], categories=ordered_leagues, ordered=True
    )

    # --- 5️⃣ Plot faceted chart ---
    fig = px.line(
        df_facet,
        x="rankingDate",
        y="leagueGlobalRank",
        color="color",
        facet_col="facetLeague",
        facet_col_wrap=facet_wrap,
        line_group="competitionName",
        hover_data=[
            "competitionName",
            "country",
            "leagueConfederationRank",
            "leagueGlobalRank",
        ],
        color_discrete_map="identity",
    )

    for trace in fig.data:

        # Skip traces with no x/y data (facet scaffolding)
        if trace.x is None or trace.y is None or len(trace.x) == 0:
            continue

        # Extract league name correctly
        # px stores the line_group in the trace.name only if color = identity
        league_name = trace.customdata[0][0] if hasattr(trace, "customdata") and trace.customdata is not None else None

        if league_name is None or league_name not in df_facet["competitionName"].unique():
            # fallback: detect league from df_facet by matching x values
            possible = df_facet[df_facet["rankingDate"].isin(trace.x)]["competitionName"].unique()
            if len(possible) == 1:
                league_name = possible[0]
            else:
                continue

        df_trace = df_facet[df_facet["competitionName"] == league_name]

        trace.customdata = np.stack(
            [
                df_trace["competitionName"],                    # 0
                df_trace["country"],                             # 1
                df_trace["leagueConfederationRank"],             # 2
                df_trace["leagueGlobalRank"],                    # 3
                df_trace["rankingDate"].dt.strftime("%Y-%m-%d"), # 4
            ],
            axis=1,
        )

        trace.hovertemplate = (
            "<b>%{customdata[0]}</b><br>"
            "Country: %{customdata[1]}<br>"
            "Confederation Rank: %{customdata[2]:,.0f}<br>"
            "Global Rank: %{customdata[3]:,.0f}<br>"
            "Date: %{customdata[4]}<br>"
            "<extra></extra>"
        )



    # --- 6️⃣ Style lines ---
    for trace in fig.data:
        league_name = trace.name
        if league_name in df_facet["competitionName"].unique():
            color_val = df_facet.loc[
                df_facet["competitionName"] == league_name, "color"
            ].iloc[0]
            width = (
                4
                if any(
                    (df_facet["competitionName"] == league_name)
                    & (df_facet["is_highlight"])
                )
                else 1.5
            )
            trace.update(line=dict(color=color_val, width=width), opacity=1.0)

    # --- 7️⃣ Update facet titles with rank ---
    rank_map = latest_rank.to_dict()
    fig.for_each_annotation(
        lambda a: a.update(
            text=f"{rank_map.get(a.text.split('=')[-1], '?'):.0f}. {a.text.split('=')[-1]}"
        )
    )

    # --- 8️⃣ Add logos next to titles ---
    if logo_urls:
        for ann in fig.layout.annotations:
            league_name = ann.text.split(". ", 1)[-1]  # extract league name
            if league_name in logo_urls:
                fig.add_layout_image(
                    dict(
                        source=logo_urls[league_name],
                        x=ann.x + 0.09,  # adjust horizontal offset
                        y=ann.y + 0.02,  # adjust vertical offset
                        xref="paper",
                        yref="paper",
                        sizex=0.03,  # logo width (relative)
                        sizey=0.05,  # logo height (relative)
                        xanchor="right",
                        yanchor="middle",
                        layer="above",
                    )
                )

    # --- 9️⃣ Layout polish ---
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text=None)
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        title=None,
        margin=dict(t=60, l=30, r=30, b=50),
        height=300 * ((len(ordered_leagues) + facet_wrap - 1) // facet_wrap),
    )

    return fig


def render_html_table(
    df: pd.DataFrame,
    columns: list = None,
    logo_col: str = None,
    color_cols: list = None,
    title: str = None,
    font_size: int = 13,
    compact: bool = True,
):
    """
    Render a DataFrame as a styled HTML table in Marimo.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to display.
    columns : list, optional
        Subset or reordering of columns to include.
    logo_col : str, optional
        Column name containing image URLs or local asset paths.
    color_cols : list, optional
        Column(s) used to color rows based on positive/negative values.
    title : str, optional
        Optional table title displayed above.
    font_size : int, default 13
        Font size for the table.
    compact : bool, default True
        If True, reduces padding and row height.
    """

    if columns:
        df = df[columns]

    # --- CSS ---
    css = f"""
    <style>
    .table-wrapper {{
      border-radius: 10px;
      overflow: hidden;
      box-shadow: 0 2px 6px rgba(0,0,0,0.08);
      margin: 10px 0;
    }}

    table {{
      border-collapse: separate;
      border-spacing: 0;
      width: 100%;
      table-layout: auto;
      font-family: Arial, sans-serif;
      font-size: {font_size}px;
    }}

    th {{
      background-color: #213C76;
      color: white;
      text-align: left;
      padding: {6 if compact else 10}px;
    }}

    td {{
      padding: {2 if compact else 10}px {6 if compact else 10}px;
      vertical-align: middle;
      text-align: left;
    }}

    tbody tr:hover {{
      background-color: rgba(33, 60, 118, 0.08) !important;
      transition: background-color 0.25s ease;
    }}

    img {{
      height: {20 if compact else 28}px;
      vertical-align: middle;
    }}
    </style>
    """

    # --- row coloring logic ---
    def row_color(row):
        if not color_cols:
            return ""
        score = 0
        for col in color_cols:
            if col in row:
                score += row[col]
        if score > 0:
            return "background-color:#eaf7ec;"  # light green
        elif score < 0:
            return "background-color:#fdecea;"  # light red
        else:
            return "background-color:#f5f5f5;"

    # --- build rows ---
    rows_html = ""
    for _, row in df.iterrows():
        style = row_color(row)
        cells = ""
        for col in df.columns:
            val = row[col]
            if col == logo_col:
                # Render image tag for logos
                val = (
                    f"<img src='{val}' style='height:{20 if compact else 28}px;'>"
                    if isinstance(val, str)
                    else "—"
                )
            cells += f"<td>{val}</td>"
        rows_html += f"<tr style='{style}'>{cells}</tr>\n"

    # --- Build table body ---
    table_html = f"""
    {css}
    <div class="table-wrapper">
    {'<h3 style="font-family:Arial;margin:4px 0;">' + title + "</h3>" if title else ""}
    <table>
      <thead>
        <tr>
          {"".join(f"<th>{c}</th>" for c in df.columns)}
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
    </div>
    """

    return mo.md(table_html)

    ######


def html_table_ranking(df):
    # --- 1️⃣ Compute rank changes ---
    summary = (
        df.sort_values("rankingDate")
        .groupby(["competitionName", "country"])
        .agg(
            first_conf=("leagueConfederationRank", "first"),
            last_conf=("leagueConfederationRank", "last"),
            first_global=("leagueGlobalRank", "first"),
            last_global=("leagueGlobalRank", "last"),
        )
        .reset_index()
    )

    summary["diff_conf"] = summary["first_conf"] - summary["last_conf"]
    summary["diff_global"] = summary["first_global"] - summary["last_global"]
    summary["pct_conf"] = summary["diff_conf"] / summary["first_conf"] * 100
    summary["pct_global"] = summary["diff_global"] / summary["first_global"] * 100

    summary = summary.sort_values("last_global")

    # --- helpers ---
    def arrow(val):
        if val > 0:
            return "<span style='color:green;'>▲</span>"
        elif val < 0:
            return "<span style='color:red;'>▼</span>"
        else:
            return "–"

    def row_color(val):
        if val > 0:
            return "#eaf7ec"
        elif val < 0:
            return "#fdecea"
        else:
            return "#f5f5f5"

    def logo_html(league):
        url = logo_urls.get(league)
        return f"<img src='{url}' style='height:20px;'>" if url else "—"

    # --- build rows ---
    rows = ""
    for _, row in summary.iterrows():
        bg = row_color(row["diff_global"])
        rows += f"""
        <tr style='background-color:;'>
            <td style='text-align:left;'>{logo_html(row["competitionName"])}</td>
            <td style='text-align:left;'><b>{row["competitionName"]}</b></td>

            <td style='text-align:center;'><b>{row["last_global"]}</b> {arrow(row["diff_global"])}
                ({abs(row["diff_global"])})
            <td style='text-align:center;'><b>{row["last_conf"]}</b> {arrow(row["diff_conf"])}
                ({abs(row["diff_conf"])})
            </td>
        </tr>
        """
    # , {abs(row['pct_global']):.1f}%
    # --- wrap in full table ---
    html_table = f"""
    <style>
    table {{
      border-collapse: collapse;
      width: 100%;
      font-family: Arial, sans-serif;
      font-size: 12px;
      table-layout: auto;
    }}



    th {{
      background-color: #213C76 !important;
      color: white;
      text-align: left;
      padding:5px;
    }}

    tr:hover {{
      background-color: #bfac74 !important;
    }}
    th, td {{
      padding: 0px 10px !important;
      margin: 0px !important;
      border: none;
      line-height: 1 !important;      /* tighten text spacing */
      height: auto !important;        /* remove min-height defaults */
      vertical-align: middle !important;  /* keep content centered */
    }}

    img {{
    padding: 0px 20px !important;
    }}

     th {{
      background-color: #213C76 !important;
      color: white;
      text-align: left;
      padding:10px !important;
    }}


    </style>

    <table>
    <thead>
    <tr >
      <th></th>
      <th style='text-align:left;' >League</th>
      <th style='text-align:center;'>Global Rank</th>
      <th style='text-align:center;'>Confederation Rank</th>
    </tr>
    </thead>
    <tbody>
    {rows}
    </tbody>
    </table>
    """

    # --- render directly ---
    return mo.md(html_table)


def plot_scatter_value(
    df, x="totalCompensation", y="Points", category="Club_x", logo_col="Logo_URL"
):
    # First create a Plotly Express scatter with trendline to get regression
    fig_temp = px.scatter(df, x=x, y=y, trendline="ols")

    # Extract R-squared value
    results = px.get_trendline_results(fig_temp)
    r_squared = results.iloc[0]["px_fit_results"].rsquared

    # Extract trendline data
    trendline = fig_temp.data[1]

    # Create new figure with Graph Objects
    fig = go.Figure()

    # Add trendline
    fig.add_trace(
        go.Scatter(
            x=trendline.x,
            y=trendline.y,
            mode="lines",
            #name=f"Trendline (R² = {r_squared:.3f})",
            name="",
            line=dict(color="rgba(255, 0, 0, 0.5)", dash="dash"),
            showlegend=False
        )
    )

    # Add invisible scatter trace
    fig.add_trace(
        go.Scatter(
            x=df[x],
            y=df[y],
            mode="markers",
            text=df[category],
            textposition="top center",
            marker=dict(opacity=0, size=10),
            # hovertemplate=f'<b>%{df[category]}</b><br>{x}: %{{x}}<br>{y}: %{{y}}<extra></extra>',
            showlegend=False,
        )
    )

    trace = fig.data[1]

    # Pre-format values into strings
    formatted_x = df[x].apply(human_format)
    formatted_y = df[y].apply(human_format)

    trace.customdata = np.stack(
        [
            df[category],   # 0 club name
            formatted_x,    # 1 formatted x value
            formatted_y,    # 2 formatted y value
        ],
        axis=1,
    )

    trace.hovertemplate = (
        "<b>%{customdata[0]}</b><br>"
        + f"{x}: " + "%{customdata[1]}<br>"
        + f"{y}: " + "%{customdata[2]}<br>"
        "<extra></extra>"
    )

    # Calculate logo size
    x_range = df[x].max() - df[x].min()
    y_range = df[y].max() - df[y].min()
    logo_size_x = 0.08 * x_range
    logo_size_y = 0.08 * y_range

    # Add logos with CORS proxy for problematic URLs
    for i, row in df.iterrows():
        logo_url = row[logo_col]

        # Use CORS proxy for AWS S3 URLs
        if "uae-proleague.s3" in logo_url:
            logo_url = f"https://corsproxy.io/?{logo_url}"

        fig.add_layout_image(
            dict(
                source=logo_url,
                x=row[x],
                y=row[y],
                xref="x",
                yref="y",
                sizex=logo_size_x,
                sizey=logo_size_y,
                xanchor="center",
                yanchor="middle",
                layer="above",
            )
        )

    # Update layout
    fig.update_layout(
        # title=f'{category} {y} vs {x}',
        title=None,
        xaxis_title=x,
        yaxis_title=y,
        hovermode="closest",
        template="plotly_white",
        margin=dict(t=60, l=30, r=30, b=50),
        hoverlabel=dict(
            bgcolor="grey",     # background color
            font_size=12,
            font_color="white",
            bordercolor="grey"
        ),
        annotations=[
            dict(
                text=f"R² = {r_squared:.3f}",
                xref="paper",
                yref="paper",
                x=0.05,
                y=0.95,
                showarrow=False,
                font=dict(size=14),
                bgcolor="rgba(255, 255, 255, 0.8)",
                bordercolor="black",
                borderwidth=1,
            )
        ],
    )

    fig._r_squared = r_squared

    return fig

