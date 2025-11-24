import re
import pandas as pd
import numpy as np
from typing import Union, List
from rapidfuzz import process, fuzz
import plotly.graph_objects as go

def normalize_name(s: str) -> str:
    """Pre-clean column name (spaces → underscores, strip)."""
    return re.sub(r'\s+', '_', s.strip())

def snake_to_camel(s: str) -> str:
    s = s.lower()
    parts = s.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])

def pascal_to_camel(s: str) -> str:
    return s[0].lower() + s[1:] if s else s

def camel_to_snake(s: str) -> str:
    s = re.sub(r'(.)([A-Z][a-z]+)', r'\1_\2', s)
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s)
    return s.lower()

def to_title_case(s: str) -> str:
    """Convert any case to Title Case (e.g., player_name → Player Name)."""
    s_snake = camel_to_snake(s)
    parts = s_snake.split("_")
    return " ".join(word.capitalize() for word in parts)

def detect_case(s: str) -> str:
    if "_" in s:
        return "snake"
    elif s.isupper():
        return "upper"
    elif s.islower():
        return "lower"
    elif s[0].islower() and re.search(r'[A-Z]', s):
        return "camel"
    elif s[0].isupper() and re.search(r'[A-Z]', s[1:]):
        return "pascal"
    elif s[0].isupper():
        return "capitalized"
    else:
        return "unknown"

def transform_names(names: Union[pd.DataFrame, List[str]], target: str = "camel") -> Union[pd.DataFrame, List[str]]:
    """
    Transform DataFrame column names OR list of strings to target case.
    target: "snake" | "camel" | "title"
    """
    # Handle list input
    if isinstance(names, list):
        items = names
    elif isinstance(names, pd.DataFrame):
        items = names.columns.tolist()
    else:
        raise TypeError("Input must be a list of strings or a pandas DataFrame.")

    new_names = []
    for col in items:
        col = normalize_name(col)
        case = detect_case(col)

        if target == "camel":
            if case == "snake" or case == "upper":
                new_names.append(snake_to_camel(col))
            elif case == "pascal":
                new_names.append(pascal_to_camel(col))
            elif case == "capitalized":
                new_names.append(col.lower())
            else:
                new_names.append(col)

        elif target == "snake":
            if case in {"camel", "pascal", "upper", "capitalized"}:
                new_names.append(camel_to_snake(col))
            else:
                new_names.append(col.lower())

        elif target == "title":
            new_names.append(to_title_case(col))

        else:
            new_names.append(col)

    # Return the same type as input
    if isinstance(names, pd.DataFrame):
        names.columns = new_names
        return names
    else:
        return new_names





# create a helper function
def fuzzy_merge(df1, df2, key1, key2, threshold=80, limit=1):
    """
    Fuzzy merge df1 and df2 on columns key1 and key2
    using RapidFuzz ratio scoring.
    """
    matches = df1[key1].apply(
        lambda x: process.extractOne(
            x, df2[key2], scorer=fuzz.token_sort_ratio
        )
    )

    df1["best_match"] = matches.apply(lambda x: x[0] if x else None)
    df1["match_score"] = matches.apply(lambda x: x[1] if x else 0)

    merged = df1.merge(df2, left_on="best_match", right_on=key2, how="left")
    return merged[merged["match_score"] >= threshold]


def gini_coefficient(x: np.ndarray) -> float:
    x = np.array(x, dtype=float)
    if np.amin(x) < 0:
        raise ValueError("Values must be non-negative")
    if np.sum(x) == 0:
        return 0
    sorted_x = np.sort(x)
    n = len(x)
    cumx = np.cumsum(sorted_x)
    return (n + 1 - 2 * np.sum(cumx) / cumx[-1]) / n

def hhi(shares):
    shares = np.array(shares, dtype=float)
    shares = shares / shares.sum()
    return np.sum(shares**2)

def normalized_hhi(shares):
    N = len(shares)
    raw_hhi = hhi(shares)
    return (raw_hhi - 1/N) / (1 - 1/N)


def load_excel(path):
    return pd.read_excel(path)


sources_column_mappings = {
        
            "opta":{
                "league": {
                    "name":"optaCompetitionName",
                    "id": "optaCompetitionId"
                },
                "country": {
                    "name":"optaCountryName",
                    "id": "optaCountryId"
                },
                "club":{
                    "name":"optaClubName",
                    "id": "optaClubId"
                    
                }
            },
        
            "sportsmonks":{
                "league": {
                    "name":"sportsmonksLeagueName",
                    "id": "sportsmonksLeagueId",
                    "code":"sportsmonksLeagueShortCode"
                },
                "country": {
                    "name":"sportsmonksCountryName",
                    "id": "sportsmonksCountryId"
                },
                "club":{
                    "name":"sportsmonksClubName",
                    "id": "sportsmonksClubId"
                    
                    
                }
        
            },
        
            "transfermarkt":{

                    "league": {
                    "name":"transfermarktLeagueId",
                    "id": "transfermarktLeagueId"
                },
                "country": {
                    "name":"transfermarktCountryName",
                    "id": "transfermarktCountryId"
                },
                "club":{
                    "name":"transfermarktClubName",
                    "id": "transfermarktClubId"
                    
                }

        
            },
            "standard":{

                "league": {
                    "name":"standardLeagueName",
                    "id": "standardLeagueId"
                },
                "country": {
                    "name":"standardCountryName",
                    "id": "standardCountryId"
                },
                "club":{
                    "name":"standardClubName",
                    "id": "standardClubId"
                    
                }

        }
    }


def get_mapped_entity(df,entity, source_from, source_to, col_type, col_name):

    from_col = sources_column_mappings.get(source_from).get(col_type).get(col_name)
    to_col = sources_column_mappings.get(source_to).get(col_type).get(col_name)
    
    return df.loc[df[from_col]==entity,to_col].iloc[0]


def get_mapping_dict(df, source_from, source_to, col_type, col_name):

    from_col = sources_column_mappings.get(source_from).get(col_type).get(col_name)
    to_col = sources_column_mappings.get(source_to).get(col_type).get(col_name)

    return df.loc[:,[from_col,to_col]].dropna().drop_duplicates().set_index(from_col)[to_col].to_dict()



def get_league_logo(df, entity_name):
    
   
    return df.loc[df["standardLeagueName"]==entity_name,"leagueImageUrl"].iloc[0]


def get_league_logo_map(df, source):

    from_col = sources_column_mappings.get(source).get("league").get("name")
        
    return df.loc[:,[from_col,"leagueImageUrl"]].drop_duplicates().set_index(from_col)["leagueImageUrl"].to_dict()


def get_country_logo(df, entity_name):
    
   
    return df.loc[df["standardCountryName"]==entity_name,"countryImageUrl"].iloc[0]


def get_country_logo_map(df, source):

    from_col = sources_column_mappings.get(source).get("country").get("name")
        
    return df.loc[:,[from_col,"countryImageUrl"]].drop_duplicates().set_index(from_col)["countryImageUrl"].to_dict()

    
def get_league_color(df, entity_name):
    
   
    return df.loc[df["standardLeagueName"]==entity_name,"leagueColor"].iloc[0]


def get_league_color_map(df, source, alt=False):

    if alt:
        league_color_col = "leagueColorAlt"
    else:
        league_color_col = "leagueColor"

    from_col = sources_column_mappings.get(source).get("league").get("name")
        
    return df.loc[:,[from_col,league_color_col]].drop_duplicates().set_index(from_col)[league_color_col].to_dict()


def get_country_color_map(df, source, alt=False):

    if alt:
        country_color_col = "countryColorAlt"
    else:
        country_color_col = "countryColor"

    from_col = sources_column_mappings.get(source).get("country").get("name")
        
    return df.loc[:,[from_col,country_color_col]].drop_duplicates().set_index(from_col)[country_color_col].to_dict()


def get_club_color(df, entity_name):
    
   
    return df.loc[df["standardClubName"]==entity_name,"clubColor"].iloc[0]


def get_club_color_map(df, source, alt=False):

    if alt:
        club_color_col = "clubColorAlt"
    else:
        club_color_col = "clubColor"

    from_col = sources_column_mappings.get(source).get("club").get("name")
        
    return df.loc[:,[from_col,club_color_col]].drop_duplicates().set_index(from_col)[club_color_col].to_dict()


def get_club_logo(df, entity_name):
    
   
    return df.loc[df["standardClubName"]==entity_name,"clubImageUrl"].iloc[0]

def get_club_logo_map(df, source):

    from_col = sources_column_mappings.get(source).get("club").get("name")
        
    return df.loc[:,[from_col,"clubImageUrl"]].drop_duplicates().set_index(from_col)["clubImageUrl"].to_dict()


def show_color_map(color_dict, title="Color Map Preview", bar_height=0.9,bargap=0.05):
    fig = go.Figure()

    for i, (label, color) in enumerate(color_dict.items()):
        fig.add_trace(go.Bar(
            x=[1],
            y=[label],
            orientation='h',
            marker_color=color,
            width=bar_height,
            
            showlegend=False,
            text=color,
            textposition='inside'
        ))

    fig.update_layout(
        title=title,
        xaxis=dict(showticklabels=False, visible=False),
        yaxis=dict(autorange="reversed"),
        height=max(400, len(color_dict) * 35),
        plot_bgcolor="white",
        margin=dict(l=120, r=100, t=80, b=30),
        bargap=bargap,
    )
    return fig.show()


def normalize_season(value, sep="/"):
    """
    Normalize season formats:
    - 2024 → '2024/2025'
    - '2024/2025' → '2024/2025'
    - '2024-2025' → '2024/2025'

    Parameters
    ----------
    value : int or str
    sep : str
        Output separator

    Returns
    -------
    str
    """
    if isinstance(value, int):
        return f"{value}{sep}{value + 1}"

    if isinstance(value, str):
        # match "2024/2025" or "2024-2025"
        match = re.match(r"(\d{4})[/-](\d{4})", value)
        if match:
            y1 = match.group(1)
            y2 = match.group(2)
            return f"{y1}{sep}{y2}"

        # match only one year
        if value.isdigit():
            year = int(value)
            return f"{year}{sep}{year + 1}"

    raise ValueError(f"Cannot parse season value: {value}")