import pandas as pd
import yaml
from pathlib import Path

CONFIG_DIR = Path(__file__).parents[2] / "config"

def load_csv(name):
    return pd.read_csv(CONFIG_DIR / name)

def load_excel(name):
    return pd.read_csv(CONFIG_DIR / name)

def load_yaml(name="colors.yaml"):
    with open(CONFIG_DIR / name, "r") as f:
        return yaml.safe_load(f)

def get_league_mapping(): return load_excel("leagues.xlsx")
def get_club_mapping(): return load_excel("clubs.xlsx")


def normalize_league_name(raw_name, source, leagues_df):
    col_map = {
        "transfermarkt": "datasource_name_transfermarkt",
        "opta": "datasource_name_opta",
        "sportsmonks": "datasource_name_sportsmonks",
    }
    col = col_map.get(source.lower())
    mapping = dict(zip(leagues_df[col], leagues_df["league_name_standard"]))
    return mapping.get(raw_name, raw_name)

def get_league_color(league_name, leagues_df):
    return leagues_df.loc[leagues_df.League==league_name,["leagueColor"]]

def get_league_logo(league_name, leagues_df):
    try:
        return leagues_df.loc[leagues_df["league_name_standard"] == league_name, "logo_url"].values[0]
    except IndexError:
        return ""


