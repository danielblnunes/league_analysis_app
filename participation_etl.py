import marimo

__generated_with = "0.17.7"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    from deltalake import DeltaTable, write_deltalake
    import json
    import os
    import re
    from pathlib import Path
    import orjson
    import numpy as np
    from datetime import date
    return DeltaTable, mo, np, pd, re, write_deltalake


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Load Data
    """).style({"color":"blue"})
    return


@app.cell
def _(DeltaTable):
    dt_season_stats = DeltaTable("../data/lake/sportsmonks/season_stats")
    filters = [
        ("season_id", "in", [17160, 26276])
    ]
    season_stats_df = dt_season_stats.to_pandas()
    return (season_stats_df,)


@app.cell
def _(DeltaTable):
    dt_squad_players = DeltaTable("../data/lake/sportsmonks/players")
    squad_players_df = dt_squad_players.to_pandas()

    dt_types = DeltaTable("../data/lake/sportsmonks/types")
    types_df = dt_types.to_pandas()

    dt_countries = DeltaTable("../data/lake/sportsmonks/countries")
    countries_df = dt_countries.to_pandas()

    dt_teams = DeltaTable("../data/lake/sportsmonks/teams")
    teams_df = dt_teams.to_pandas()

    dt_seasons = DeltaTable("../data/lake/sportsmonks/seasons")
    seasons_df = dt_seasons.to_pandas()
    seasons_df = seasons_df[["season_id","season_name","starting_at","ending_at","league_id","league_name"]].rename(columns={"starting_at":"season_starting_at","ending_at":"season_ending_at"})

    dt_lineps = DeltaTable("../data/lake/sportsmonks/lineups")
    lineups_df = dt_lineps.to_pandas()
    lineups_df = lineups_df[["season_id","fixture_id", "team_id","player_id","type_id","formation_position","position_id"]]

    return (
        countries_df,
        lineups_df,
        seasons_df,
        squad_players_df,
        teams_df,
        types_df,
    )


@app.cell
def _(re, types_df):
    position_dict = types_df[types_df.model_type=="position"][["id","name"]].set_index("id")["name"].to_dict()

    age_group_order = {'30–34':3, 'Under 23':1, '24–29':2, '35+':4, 'Unknown':5}

    def normalize_season(season: str) -> str:
        """
        Converts season names to consistent YYYY/YYYY+1 format.
        - If season is already in format '2024/2025', return as is.
        - If season is a single year like '2024', convert to '2024/2025'.
        """

        season = str(season).strip()

        # Case 1: Already "YYYY/YYYY"
        if re.fullmatch(r"\d{4}/\d{4}", season):
            return season

        # Case 2: Single year "YYYY"
        if re.fullmatch(r"\d{4}", season):
            year = int(season)
            return f"{year}/{year+1}"

        # Anything else → return original or raise error if you prefer
        return season
    return age_group_order, normalize_season, position_dict


@app.cell
def _(lineups_df, season_stats_df, types_df):
    stats_df = season_stats_df.merge(types_df[["id","name"]], left_on="type_id",right_on="id",how="left").rename(columns={"name":"stat_name"}).reset_index()

    minutes_df = df =  stats_df[stats_df.type_id==119][["season_id","fixture_id","player_id","team_id","data_value"]]
    minutes_df = minutes_df.rename(columns={"data_value":"minutes"})
    #minutes_df = minutes_df.groupby(["season_id","team_id","player_id"]).agg(minutes=("data_value","sum"),avg_minutes=("data_value","mean"),number_matches=("fixture_id","count")).reset_index()

    minutes_df = lineups_df.merge(minutes_df,left_on=["season_id","fixture_id","team_id","player_id"], right_on=["season_id","fixture_id","team_id","player_id"], how="left")
    return (minutes_df,)


@app.cell
def _(squad_players_df):
    squads = squads_ref =  squad_players_df[['player_id','team_id', 'season_id','player_country_id',
           'player_nationality_id','player_name','player_birthdate']]

    return (squads,)


@app.cell
def _(
    age_group_order,
    countries_df,
    minutes_df,
    normalize_season,
    np,
    pd,
    position_dict,
    seasons_df,
    squads,
    teams_df,
):
    squad_minutes = minutes_df.merge(squads, left_on=["season_id","team_id","player_id"], right_on=["season_id","team_id","player_id"], how="left")

    #squad_minutes["avg_minutes"] = squad_minutes["avg_minutes"].fillna(0)
    #squad_minutes["minutes"] = squad_minutes["minutes"].fillna(0)
    #squad_minutes["number_matches"] = squad_minutes["number_matches"].fillna(0)

    squad_minutes = squad_minutes.merge(seasons_df,left_on="season_id", right_on="season_id",how="left")

    birth = pd.to_datetime(squad_minutes["player_birthdate"])
    ref = pd.to_datetime(squad_minutes["season_starting_at"])

    squad_minutes["player_age"] = (
        ref.dt.year - birth.dt.year
        - ((ref.dt.month * 100 + ref.dt.day) < (birth.dt.month * 100 + birth.dt.day))
    )

    conditions = [
        squad_minutes["player_age"] <= 23,
        squad_minutes["player_age"].between(24, 29),
        squad_minutes["player_age"].between(30, 34),
        squad_minutes["player_age"] >= 35
    ]

    choices = ["Under 23", "24–29", "30–34", "35+"]

    squad_minutes["age_group"] = np.select(conditions, choices, default="Unknown")


    conditions_alt = [
        squad_minutes["player_age"] <= 21,
        squad_minutes["player_age"].between(22, 29),
        squad_minutes["player_age"].between(30, 34),
        squad_minutes["player_age"] >= 35
    ]

    choices_alt = ["Under 21", "24–29", "30–34", "35+"]

    squad_minutes["age_group_alt"] = np.select(conditions_alt, choices_alt, default="Unknown")

    squad_minutes["age_group_order"] = squad_minutes["age_group"].map(age_group_order)

    squad_minutes = squad_minutes.merge(teams_df[["team_id","team_name","country_id","country_name"]].drop_duplicates(), left_on="team_id", right_on="team_id",how="left")


    countries_players = countries_df[["id","name"]].rename(columns={"id":"player_country_id","name":"player_country_name"})
    nationality_players = countries_df[["id","name"]].rename(columns={"id":"player_nationality_id","name":"player_nationality_name"})

    squad_minutes = squad_minutes.merge(countries_players,left_on="player_country_id", right_on="player_country_id", how="left").merge(nationality_players,left_on="player_nationality_id",right_on="player_nationality_id",how="left")

    squad_minutes["same_country"] = (
        squad_minutes["player_country_id"].fillna(-1) 
        == 
        squad_minutes["player_nationality_id"].fillna(-1)
    )


    squad_minutes["player_nationality_name"] = squad_minutes["player_nationality_name"].fillna(squad_minutes["player_country_name"])

    squad_minutes["nat_status"] = np.select(
        [
            squad_minutes["player_nationality_name"].isna() | squad_minutes["country_name"].isna(),
            squad_minutes["player_nationality_name"] == squad_minutes["country_name"],
        ],
        [
            "Missing",
            "National",
        ],
        default="Foreign"
    )

    squad_minutes["season_name"] = squad_minutes["season_name"].apply(normalize_season)
    squad_minutes = squad_minutes.assign(is_u23=lambda x: x['age_group'].eq("Under 23"))
    squad_minutes["is_starter"] = squad_minutes["formation_position"].fillna(12).astype(int) <= 11

    squad_minutes["position_name"] = squad_minutes["position_id"].map(position_dict)
    return (squad_minutes,)


@app.cell
def _(squad_minutes):
    squad_minutes
    return


@app.cell
def _(squad_minutes, write_deltalake):
    write_deltalake(
        data=squad_minutes,
        table_or_uri="../data/lake/gold/sportsmonks/minutes_played",
        mode="overwrite",
        #partition_by=["country"],

    )
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
