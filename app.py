import marimo

__generated_with = "0.17.7"
app = marimo.App(
    width="medium",
    css_file="custom.css",
    html_head_file="head.html",
)


@app.cell(hide_code=True)
def _(mo):

    mo.nav_menu({
    "/": "Home",
     "/league-performance": "League Benchmarking", 
    "/analysis": "Policy Impact Analysis",

        "/participation": "Participation Analysis",
    })
    return


@app.cell
def _(mo):
    mo.image(src="assets/images/uaepl_banner.png",style={"justify":"center"})
    return


@app.cell(hide_code=True)
def _(mo, uaepl_logo_landscape):
    mo.md(f"""
    <div class="containercentered"> <b class="top-font">LEAGUE COMPETITIVENESS AND PERFORMANCE</b><span>{uaepl_logo_landscape}</span></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div class = "ptext">This report provides a comprehensive assessment of league competitiveness and attractiveness through comparative analysis with peer leagues. By examining club performance, international standings, market dynamics, and competitive balance metrics, the analysis establishes a framework for monitoring league development, evaluating policy effectiveness, and informing strategic decision-making on regulatory measures that drive sustainable growth.<br></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    transfermarkt_text = mo.md("""

    Transfermarkt uses a crowdsourced "wisdom of the crowd" approach rather than algorithmic calculations. The platform employs over 80 staff members and more than 1,000 volunteers who debate and determine player values through community forums. Users submit evidence-based arguments about market values, which staff members review alongside their own research to arrive at final figures. The methodology considers transfer bids received, actual fees paid, players' roles within clubs, performance at season start, personal transfer situations, and contract lengths. However, these valuations explicitly aim to reflect expected market value rather than actual transfer fees.<br>
    Team valuations aggregate individual player values, while league valuations sum all club values within a competition. The platform updates values at scheduled intervals throughout the season, with different leagues receiving updates on different dates. Despite its subjective methodology, Transfermarkt has become the de facto industry standard, with clubs, agents, and even legal proceedings using these figures as reference points. Research validates this approach. Academic studies show Transfermarkt valuations correlate strongly with actual transfer outcomes and can predict international soccer results effectively.

    #### **Alternative Valuation Platforms and Models**
    - **CIES Football Observatory** employs a scientific statistical model
    - **Football Benchmark** (formerly KPMG Football Benchmark) uses proprietary algorithms
    - **TransferRoom** created an Estimated Transfer Value based on data from their platform

    #### References
    - [Testing the Wisdom of Crowds in the field](https://www.sciencedirect.com/science/article/abs/pii/S0169207017300754)
    - [Information Precision in Online Communities: Player Valuations on www.Transfermarkt.De](https://journals.sagepub.com/doi/10.1177/155862351801300402?utm_source=researchgate.net&medium=article)
    """)


    mo.md(f"""
    <span class="custom-title">WITHIN-LEAGUE PERFORMANCE ANALYSIS</span>

    <div class="ptext">This section evaluates club performance relative to their financial positioning by comparing league standings against market valuations. The analysis reveals which clubs maximize their resources effectively versus those underperforming relative to their market strength.<br><br>

    <b>-  Methodology</b>: Clubs are ranked by both league points and market value. The differential between these rankings identifies performance patterns—clubs positioned above the diagonal trend line outperform their market value expectations, while those below underperform.<br><br>

    <b>-  Season Performance Matrix</b>: Scatter plot displaying market value rank (x-axis) versus league position (y-axis) with reference diagonal and individual club markers highlighting over/underperformance patterns for the current season<br><br>

    <b>-  Multi-Season Performance Trajectory</b>: Five-season trend analysis tracking individual club performance consistency and evolution patterns<br><br>

    {mo.hstack( ["",mo.accordion(
        {
            "**Transfermarkt Player Valuation Methodology**": transfermarkt_text
        }
    ),""],justify="start")}


    </div>
    """)
    return


@app.cell(hide_code=True)
def _(filtered_combined_df, mo):
    clubs_drop = mo.ui.dropdown(filtered_combined_df.Club_x.unique(), value=filtered_combined_df.Club_x.unique()[0], label="Clubs")
    return (clubs_drop,)


@app.cell(hide_code=True)
def _(combined_df, mo):
    leagues_drop = mo.ui.dropdown(combined_df.League.unique(),value="Pro League" ,label="League")
    seasons_drop = mo.ui.dropdown(combined_df.Season.unique(), value = "2024/2025",label="Season")
    return leagues_drop, seasons_drop


@app.cell
def test_cell_html(
    combined_df,
    leagues_drop,
    mo,
    over_under_performance_plot,
    seasons_drop,
    transfermarkt_logo,
):


    filtered_combined_df = combined_df[(combined_df.League==leagues_drop.value) & (combined_df.Season==seasons_drop.value)]

    over_under_plot = over_under_performance_plot(filtered_combined_df)


    title_over_under = mo.md("""
    <span class="custom-font">OVER/UNDER PERFORMANCE</span>
    """
    )

    subtitle_over_under = mo.md(f"""<span class="subtitle-font">LEAGUE POSITION VS MARKET VALUE FOR <b>{seasons_drop.value}</b> SEASON</span>"""
    )

    chart_over_under = mo.vstack([mo.hstack([mo.vstack([title_over_under, subtitle_over_under],align="start", justify="center"),transfermarkt_logo], align="stretch",justify="space-around"),over_under_plot])

    mo.vstack([mo.hstack([leagues_drop,seasons_drop], justify="center"),chart_over_under])
    return (filtered_combined_df,)


@app.cell(hide_code=True)
def _(
    clubs_drop,
    clubs_mapping,
    combined_df,
    filtered_combined_df,
    fuzzy_merge,
    leagues_drop,
    mo,
    over_under_performance_highlight,
    pd,
    utils,
):
    clubs_logos_df = pd.read_excel("assets/images/logos/uaepl_logos.xlsx")

    combined_filtered = fuzzy_merge(df1=filtered_combined_df,df2=clubs_logos_df,key1="Club_x", key2="clubName", threshold=40)

    if leagues_drop.value == "Pro League":
        club = combined_df[combined_df.Club_x==clubs_drop.value].Club_x.iloc[0]

        club_combined_df = combined_df[(combined_df.League==leagues_drop.value)]

        global_league_plot = over_under_performance_highlight(club_combined_df, clubs_drop.value, clubs_mapping)

        title_global = mo.md("""
        <span class="custom-font">OVER/UNDER PERFORMANCE TREND</span>
        """
        )

        subtitle_global = mo.md(f"<span class='subtitle-font'>RANK DIFFERENTIAL LEAGUE POSITION VS MARKET VALUE FOR <b>{clubs_drop.value.upper()}</b>  ACROSS SEASONS</span>"
        )

        mapped_club = utils.get_mapped_entity(clubs_mapping,entity =club, source_from="transfermarkt",source_to="standard",col_name="name",col_type="club")

        logo_url = utils.get_club_logo(clubs_mapping,entity_name=mapped_club)

        club_src = (
            combined_filtered[combined_filtered.Club_x==clubs_drop.value].url.iloc[0]
        )
        club_logo = mo.image(src=logo_url, width="85px", height="45px", rounded=True)

        chart_over_under_seasons = mo.vstack([mo.hstack([mo.vstack([title_global, subtitle_global],align="start", justify="center"),mo.hstack([club_logo], align="center", justify="center")], align="center",justify="center"),global_league_plot])


        over_under = mo.vstack([clubs_drop,chart_over_under_seasons])

    over_under
    return (clubs_logos_df,)


@app.cell(hide_code=True)
def _(
    market_value_contract_value_24_25,
    mo,
    over_under_performance_plot,
    transfermarkt_logo,
):
    def plot_o_u_points_contract(df,x_col,y_col,diff_col):


        over_under_plot = over_under_performance_plot(df,x_col,y_col,diff_col)


        season_name = "2024/2025"

        title_over_under = mo.md("""
        <span class="custom-font">PERFORMANCE RELATIVE TO CONTRACT VALUE</span>
        """
        )

        subtitle_over_under = mo.md(f"""<span class="subtitle-font">LEAGUE POSITION VS CONTRACT VALUE FOR <b>{season_name}</b> SEASON</span>"""
        )

        chart_over_under = mo.vstack([mo.hstack([mo.vstack([title_over_under, subtitle_over_under],align="start", justify="center"),transfermarkt_logo], align="stretch",justify="space-around"),over_under_plot])

        return chart_over_under

    plot_o_u_points_contract(market_value_contract_value_24_25,"totalRank","Rank","rankDiffMarketContractTotal")
    return


@app.cell(hide_code=True)
def _(mo, plot_scatter_value, transfermarkt_logo, value_24_25_df):
    # Usage:

    def plot_contract_market_value():

        over_under_plot = plot_scatter_value(value_24_25_df, x='Average Player Compensation', y='Average Market Value', logo_col='url', category='Club_x')


        season_name = "2024/2025"

        title_over_under = mo.md("""
        <span class="custom-font">MARKET VALUE RELATIVE TO CONTRACT VALUE</span>
        """
        )

        subtitle_over_under = mo.md(f"""<span class="subtitle-font">AVERAGE MARKET VALUE VS AVERAGE PLAYER COMPENSATION FOR <b>{season_name}</b> SEASON</span>"""
        )

        chart_over_under = mo.vstack([mo.hstack([mo.vstack([title_over_under, subtitle_over_under],align="start", justify="center"),transfermarkt_logo], align="stretch",justify="space-around"),over_under_plot])

        return chart_over_under

    plot_contract_market_value()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    <span class="custom-title">AFC CHAMPIONS LEAGUE PERFORMANCE</span>

    <div class="ptext">This analysis examines competitive depth and success within Asia's premier club competition across the past four seasons, utilizing three key performance indicators per participating nation:<br><br>

    <b>Metrics:</b><br>

    - <b>Average Appearances per Club:</b> Participation frequency indicating consistent qualification ability<br>

    - <b>Number of Participating Teams:</b> Breadth of league representation in continental competition<br>

    - <b>Average Stage Points per Team:</b> Weighted progression metric assigning incremental values to competition stages (Qualifying Round: 1 point, Group Stage: 2 points, Playoff: 3 points, etc.), measuring how deeply clubs advance<br><br>


    Multi-season comparative chart displaying selected metric by country across four seasons<br><br>

    </div>
    """)
    return


@app.cell(hide_code=True)
def _(country_competition_appearances_stage_wins, mo):
    countries_multiselect = mo.ui.multiselect(country_competition_appearances_stage_wins.country.unique(),label="Countries",value=["United Arab Emirates", "Saudi Arabia", "Japan","Korea Republic", "Qatar"])

    competition_singleselect = mo.ui.dropdown(country_competition_appearances_stage_wins.competition_name.unique(),label="Competition",value="AFC Champions League Elite")

    value_mapping = {"Appearances":"appearances", "Number Teams":"nr_teams", "Points": "points","Average Stage Points":"avg_per_stage_points_per_team", "Average Appearances":"avg_appearances_per_team"}

    value_selection = mo.ui.dropdown(value_mapping.keys(), label="Type", value="Average Stage Points")
    return (
        competition_singleselect,
        countries_multiselect,
        value_mapping,
        value_selection,
    )


@app.cell(hide_code=True)
def _(
    competition_singleselect,
    countries_multiselect,
    country_competition_appearances_stage_wins,
    mo,
    value_selection,
):
    country_selected_list = country_competition_appearances_stage_wins[country_competition_appearances_stage_wins.country.isin(countries_multiselect.value)]["country"].unique()
    country_highlight =  mo.ui.dropdown(country_selected_list,label="Highlight",value=None)
    selections_countries_competition = mo.hstack([countries_multiselect,competition_singleselect,country_highlight,value_selection], justify="center",)
    return country_highlight, selections_countries_competition


@app.cell(hide_code=True)
def _(
    afc_champions_league_ids,
    competition_singleselect,
    countries_multiselect,
    country_competition_appearances_stage_wins,
    country_highlight,
    leagues_df,
    leagues_mapping,
    mo,
    plot_competition_country_bars_highlight_line,
    selections_countries_competition,
    value_mapping,
    value_selection,
):
    df_selected = country_competition_appearances_stage_wins[country_competition_appearances_stage_wins.country.isin(countries_multiselect.value)]

    value_col = value_mapping[value_selection.value]

    plot_competition_seasonal = plot_competition_country_bars_highlight_line(df_selected, countries_multiselect.value, competition_singleselect.value,highlight_country=country_highlight.value, value_col=value_col, country_mappings=leagues_mapping)


    competition_url = leagues_df.loc[(leagues_df.id.isin(afc_champions_league_ids))&(leagues_df.name==competition_singleselect.value),"image_path"].values[0]

    competition_logo_icon = mo.image(src=competition_url, width="80px", height="60px", rounded=True)


    logos = mo.hstack([competition_logo_icon], align="center", justify="end")

    title_afc = mo.md(f"""<span class="custom-font">{value_selection.value.upper()}</span>""")

    subtitle_afc = mo.md(f"""<span class="subtitle-font">NUMBER POINTS GIVEN BY HOW FAR EACH TEAM REACHES</span>"""
    )


    chart = mo.vstack([mo.hstack([mo.vstack([title_afc, subtitle_afc],gap=-1,align="start", justify="center"),logos], align="center",justify="space-around", gap=12.5),plot_competition_seasonal])

    mo.vstack([selections_countries_competition,chart])
    return


@app.cell(hide_code=True)
def _(leagues_mapping, market_value_df, mo, utils):
    mapping_transfer_opta = utils.get_mapping_dict(leagues_mapping,"transfermarkt", "opta",col_type="league",col_name="name")

    market_value_df["League"] = market_value_df.League.replace(mapping_transfer_opta)
    leagues_selection = mo.ui.multiselect(market_value_df.League.unique(), label="Leagues", value=[ 'J1 League', 'K League 1',  'Stars League', 'Saudi League', 'Pro League'])

    league_highlighted = mo.ui.dropdown(market_value_df.League.unique(), label="League Highlight", value=None)
    agg_selection = mo.ui.dropdown(["Average","Total"], label="Type", value="Total")
    league_market_value_selections = mo.hstack([leagues_selection,league_highlighted,agg_selection], justify="center" )
    return (
        agg_selection,
        league_highlighted,
        league_market_value_selections,
        leagues_selection,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <span class="custom-title">MARKET VALUE TRENDS</span>

    <div class="ptext">
    Market valuation analysis tracks the financial evolution of leagues over six seasons, providing insight into growth trajectories, investment patterns, and relative positioning within the global football ecosystem.<br><br>

    <b>Key Analysis Dimensions:</b><br>

    - <b>Aggregate League Valuations:</b> Transfermarkt-based market value progression across selected leagues<br>

    - <b>Player Origin Analysis:</b> Distribution of market value between domestic and foreign players<br>

    - <b>Transfer Activity:</b> Net transfer expenditure and investment patterns<br><br>


    <b>Visual:</b> Multi-league market value evolution chart (2020-2025 seasons)<br><br>

    </div>
    """)
    return


@app.cell(hide_code=True)
def _(
    agg_selection,
    league_highlighted,
    league_market_value_selections,
    leagues_mapping,
    leagues_selection,
    market_value_df,
    mo,
    plot_leagues_market_value,
    transfermarkt_logo,
):
    agg= "Total"

    leagues_market_value_plot = plot_leagues_market_value(market_value_df, league_selections=leagues_selection.value, highlight_league= league_highlighted.value,agg = agg_selection.value,leagues_mapping=leagues_mapping)

    logo_market_value = mo.hstack([transfermarkt_logo], align="center", justify="center")

    title_market_value = mo.md(f"""<span class="custom-font">{agg_selection.value.upper()} MARKET VALUE</span>""")

    subtitle_market_value  = mo.md("""<span class="subtitle-font">MARKET VALUE ACCORDING TO TRANSFERMARKT</span>""")

    mo.vstack([ league_market_value_selections ,mo.vstack([mo.hstack([mo.vstack([title_market_value, subtitle_market_value],gap=-1,align="start", justify="center"),logo_market_value], align="center",justify="end", gap=12.5),leagues_market_value_plot])])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <span class="custom-title">COMPETITIVE BALANCE ASSESSMENT</span>

    <div class="ptext">League competitiveness and attractiveness correlate strongly with competitive balance—the degree of parity among clubs. Greater balance typically enhances fan engagement through increased outcome uncertainty and more compelling matchups throughout the season.Multiple statistical measures assess competitive balance across both sporting performance (points distribution) and financial resources (market value distribution):<br><br>

    <b>METRICS EMPLOYED</b><br>
    <b>Gini Coefficient:</b> Measures inequality in distribution, ranging from 0 (perfect equality) to 1 (complete inequality). Lower values indicate more balanced competition.<br>

    <b>Herfindahl-Hirschman Index (HHI):</b> Quantifies market concentration, with values approaching 0 indicating high competition and values approaching 1 (or 10,000 in normalized form) indicating concentration among few entities.<br>

    <b>Championship Diversity:</b> Count of unique title-winning clubs over the analysis period, indicating competitive openness.<br>
    <br>

    <b>VISUALS</b><br>
    <b>Inequality Trends:</b> Gini Coefficient evolution for points and market value distributions across seasons and leagues<br>

    <b>Concentration Analysis:</b> HHI progression tracking competitive concentration patterns<br>

    <b>Quadrant Analysis:</b> Gini versus HHI scatter plot positioning leagues based on inequality and concentration relationships for points or market value distributions<br>
    <br>
    <b>INTERPRETATION GUIDELINES:</b><br>

    <b>Gini Coefficient:</b> Values below 0.3 suggest balanced leagues; 0.3-0.5 indicate moderate inequality; above 0.5 reflect high concentration<br>

    <b>HHI:</b> Values below 0.15 indicate competitive markets; 0.15-0.25 show moderate concentration; above 0.25 suggest high concentration among top clubs<br><br>
    </div>
    """)
    return


@app.cell
def _(combined_df):
    combined_df.League.unique()
    return


@app.cell(hide_code=True)
def _(competitive_measures, mo):
    competitive_measures_league = mo.ui.multiselect(competitive_measures.League.unique(), label="Leagues", value=[  'Saudi League', 'Stars League', 'J1 League',
           'K League 1', 'Pro League'])

    competitive_measures_season = mo.ui.multiselect(competitive_measures.Season.unique(), label="Seasons", value=competitive_measures.Season.unique()[:-1])

    competitive_measures_highlight = mo.ui.dropdown(competitive_measures.League.unique(), label="League Highlight", value=None)

    competitive_selections = mo.hstack([competitive_measures_league,competitive_measures_season,competitive_measures_highlight],justify="center")
    return (
        competitive_measures_highlight,
        competitive_measures_league,
        competitive_measures_season,
    )


@app.cell(hide_code=True)
def _(
    competitive_balance_plot,
    competitive_measures,
    competitive_measures_highlight,
    competitive_measures_league,
    competitive_measures_season,
    competitive_quadrant_measure,
    leagues_mapping,
):
    competitive_balance_plot(competitive_measures,league_selections=competitive_measures_league,season_selections=competitive_measures_season,highlight_league=competitive_measures_highlight,measure=competitive_quadrant_measure,uaepl_logo="",leagues_mapping=leagues_mapping)
    return


@app.cell(hide_code=True)
def _(competitive_measures, mo):
    competitive_quadrant_league = mo.ui.multiselect(competitive_measures.League.unique(), label="Leagues", value=[ 'Saudi League', 'Stars League', 'J1 League',
           'K League 1', 'Pro League'])

    competitive_quadrant_season = mo.ui.dropdown(competitive_measures.Season.unique(), label="Seasons",value="2024/2025" )

    competitive_quadrant_highlight = mo.ui.dropdown(competitive_measures.League.unique(), label="League Highlight", value=None)

    competitive_quadrant_measure =  mo.ui.dropdown(["Gini Points", "Gini Value","HHI Points","HHI Value"], label="Measure", value="Gini Points")

    competitive_quadrant_selections = mo.hstack([competitive_quadrant_league,competitive_quadrant_season, competitive_quadrant_measure],justify="center")
    return (
        competitive_quadrant_league,
        competitive_quadrant_measure,
        competitive_quadrant_season,
        competitive_quadrant_selections,
    )


@app.cell(hide_code=True)
def test_cell_3(
    competitive_measures,
    competitive_quadrant_league,
    competitive_quadrant_season,
    competitive_quadrant_selections,
    leagues_mapping,
    mo,
    plot_gini_hhi_quadrants,
    uaepl_logo_landscape,
):
    measure_quadrant = "Points"

    plot_quadrant = plot_gini_hhi_quadrants(competitive_measures,leagues_selection=competitive_quadrant_league,seasons_selection= competitive_quadrant_season, measure=measure_quadrant, leagues_mapping=leagues_mapping)


    if measure_quadrant=="Value":
        measure_quadrant = "Market Value"



    title_quadrant = mo.md(f"""<span class="custom-font">LEAGUES {measure_quadrant.upper()} BALANCE - GINI VS HHI </span>""")
    subtitle_quadrant = mo.md(f"""<span class="subtitle-font"><b>{measure_quadrant.upper()}</b> DISTRIBUTION BENCHMARKING LEAGUES FOR <b>{competitive_quadrant_season.value}</b></span>""")

    logo_uaepl = mo.hstack([uaepl_logo_landscape,], align="center", justify="center")

    mo.vstack(
            [competitive_quadrant_selections,
                   mo.vstack(
                       [mo.hstack(
                           [mo.vstack(
                               [title_quadrant,subtitle_quadrant],gap=-1,align="start", justify="center")], align="center", gap=8),plot_quadrant])])
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    opta_text = mo.md("""

    Opta’s rankings are based on a hierarchical Elo-based rating system that scores over 13,000 football teams from 183 countries globally on a scale from 0 (lowest) to 100 (highest). The system analyzes match results from millions of games since 1990, updating points after each result; teams gain or lose Elo points based on the opponent's strength, victory margin, and competition context. To make rankings comparable worldwide, Opta’s algorithm combines team-level Elo with adjustments for league, country, and continent, providing a multi-dimensional assessment of relative strength. Rankings are updated daily and are used for cross-league, cross-continent comparisons by analysts, clubs, media, and bettors. For the full explanation and public reference, see the Opta Power Rankings page on [The Analyst](https://theanalyst.com/articles/opta-power-rankings-update-2024-25-biggest-winners-losers).
    """)


    mo.md(f"""
    <span class="custom-title">OPTA POWER RANKINGS</span>
    <div class="ptext">
    The Opta Power Rankings system employs a modified Elo methodology to quantify league strength based on international competitive results. This metric serves as a reliable proxy for assessing relative league quality and global standing through systematic tracking of cross-border match outcomes.<br><br>


    - <b>Confederation Rankings:</b> Positional trends within respective continental federations<br>

    - <b>Global Rankings:</b> Worldwide league positioning and movement<br>
    - <b>Club Global Rankings:</b> Individual club performance in worldwide context<br>

    - <b>Club Confederation Rankings:</b> Club standings within continental competition<br>
    <br><br>

    {mo.hstack( ["",mo.accordion(
        {
            "**Opta Power Rankings Explained**": opta_text
        }
    ),""], justify="start")}
    <br>
    </div>
    """)



    return


@app.cell(hide_code=True)
def _(mo, pr_df):
    confederations = mo.ui.multiselect(pr_df.confederationName.unique(),label="Confederations", value=["AFC","UEFA"])
    return (confederations,)


@app.cell(hide_code=True)
def _(confederations, mo, pr_df):
    countries = mo.ui.multiselect(pr_df[pr_df.confederationName.isin(["AFC"])].country.unique(),label="Countries",value=["United Arab Emirates","Saudi Arabia","Qatar","Korea Republic","Japan"])
    countries_global = mo.ui.multiselect(pr_df[pr_df.confederationName.isin(confederations.value)].country.unique(),label="Countries",value=["United Arab Emirates","Saudi Arabia","Qatar","Korea Republic","Japan","England","Spain","Italy","Germany"])
    return countries, countries_global


@app.cell(hide_code=True)
def _(confederations, countries, countries_global, mo, pr_df):
    leagues = mo.ui.multiselect(pr_df[pr_df.country.isin(countries.value)].competitionName.unique(),label="Leagues", value=[

      "Saudi League",
      "J1 League",
      "Pro League",
      "K League 1",
      "Stars League"
    ])

    leagues_global = mo.ui.multiselect(pr_df[pr_df.country.isin(countries_global.value)].competitionName.unique(),label="Leagues", value=[

      "Saudi League",
      "J1 League",
      "Pro League",
      "K League 1",
      "Stars League",
        "Premier League"
    ])


    power_rankings_selections = mo.hstack([confederations,countries,leagues], justify="center")
    return leagues, leagues_global


@app.cell(hide_code=True)
def _(
    confederations,
    countries,
    leagues,
    leagues_mapping,
    mo,
    opta_logo,
    plot_confederation_league_rankings,
    pr_df,
):
    conf_league_plot = plot_confederation_league_rankings(pr_df,confederations=confederations.value,countries=countries.value,highlight_league=None,leagues=leagues.value, leagues_mapping=leagues_mapping)

    title = mo.md("""
    <span class="custom-font">LEAGUE POWER RANKING IN AFC</span>
    """
    )

    subtitle = mo.md("""

    <span class="subtitle-font">OPTA POWER RANKINGS BENCHMARK LEAGUES</span>
    """
    )

    confederations_selections = mo.hstack([countries,leagues], justify="center")

    league_rankings_frame = mo.vstack([confederations_selections,mo.vstack([mo.hstack([mo.vstack([title, subtitle],align="start", justify="center",gap=-1),opta_logo], align="center",justify="space-around", gap=5.5),conf_league_plot])], gap=1.5)

    league_rankings_frame
    return


@app.cell(hide_code=True)
def _(
    confederations,
    countries_global,
    leagues_global,
    leagues_mapping,
    mo,
    opta_logo,
    plot_global_league_rankings,
    pr_df,
):
    global_league_power_ranking_plot = plot_global_league_rankings(pr_df,countries=countries_global.value,leagues=leagues_global.value, highlight_league=None,leagues_mapping=leagues_mapping)

    title_global_pr = mo.md("""
    <span class="custom-font">LEAGUE GLOBAL POWER RANKING</span>
    """
    )

    subtitle_global_pr = mo.md("""

    <span class="subtitle-font">OPTA POWER RANKINGS BENCHMARK LEAGUES</span>
    """
    )

    global_selections = mo.hstack([confederations, countries_global, leagues_global], justify="center")

    mo.vstack([global_selections,mo.hstack([mo.vstack([title_global_pr, subtitle_global_pr],gap=-1,align="start", justify="center"),opta_logo], align="center",justify="space-around", gap=10.5),global_league_power_ranking_plot])
    return


@app.cell(hide_code=True)
def _(
    countries_global,
    leagues_global,
    leagues_mapping,
    plot_global_league_rankings_faceted_highlight,
    pr_df,
):
    plot_global_league_rankings_faceted_highlight(pr_df,countries=countries_global.value,leagues=leagues_global.value,leagues_mapping=leagues_mapping)
    return


@app.cell(hide_code=True)
def _(
    club_highlight,
    clubs_mapping,
    clubs_selection,
    countries_global,
    leagues_global,
    mo,
    opta_logo,
    plot_club_rankings,
    power_rankings_selection,
    pr_df,
    type_ranking,
):
    def plot_club_rank():


        title_global_pr = mo.md(f"""
        <span class="custom-font">CLUB {type_ranking.value.upper()} POWER RANKING</span>
        """
        )

        subtitle_global_pr = mo.md("""

        <span class="subtitle-font">OPTA POWER RANKINGS BENCHMARK LEAGUES</span>

        """
        )

        plot_club = plot_club_rankings(pr_df,clubs_mapping,countries=countries_global.value,leagues=leagues_global.value,type_ranking=type_ranking.value,clubs_selected = clubs_selection.value,  highlight_club=club_highlight.value)

        return mo.vstack([power_rankings_selection,\
                   mo.hstack([mo.vstack([title_global_pr,\
                                         subtitle_global_pr],gap=-1,align="start", justify="center"),opta_logo],\
                             align="center",justify="space-around", gap=10.5),plot_club])

    plot_club_rank()
    return


@app.cell(hide_code=True)
def _(df, html_table_ranking, mo):
    mo.md(f"""
    <div class="content-layout">
        <div class="left-panel">
            {html_table_ranking(df)}
        </div>

        <div class="right-panel">
            <span class="custom-title">DATA</span>
            <div class="ptext">
                The analysis integrates multiple data providers to ensure comprehensive coverage and cross-validation:<br><br>

                - <b>Opta Sports:</b> Power rankings, match statistics, and performance analytics<br>
                - <b>Transfermarkt:</b> Market valuations, transfer activity, and squad composition data<br>
                - <b>Sportsmonks:</b> Supplementary league and match data<br>
                - <b>Additional Sources:</b> Confederation records and financial disclosures<br><br>
            </div>
        </div>
    </div>
    """)
    return


@app.cell(hide_code=True)
def _(countries, leagues, mo):
    league = mo.ui.dropdown(leagues.value,label="Leagues", value="Pro League"
        )
    country_selection = mo.ui.dropdown(countries.value,label="Country", value=countries.value[0]
        )
    type_ranking = mo.ui.dropdown(["Global","Confederation"],label="Type", value="Global")
    return (type_ranking,)


@app.cell(hide_code=True)
def _(countries_global, leagues_global, mo, pr_df, type_ranking):
    clubs = pr_df[(pr_df.country.isin(countries_global.value))&(pr_df.competitionName.isin(leagues_global.value))].contestantClubName.unique()

    club_highlight = mo.ui.dropdown(clubs,label="Club Highlight", searchable=True)

    selection_clubs = ['Liverpool FC', 'Arsenal FC', 'Manchester City FC', 'Chelsea FC', 'Aston Villa FC', 'Newcastle United FC', 'Crystal Palace FC', 'Brighton & Hove Albion FC', 'AFC Bournemouth', 'Brentford FC', 'Nottingham Forest FC', 'Manchester United FC', 'Everton FC', 'Tottenham Hotspur FC', 'Fulham FC', 'West Ham United FC', 'Wolverhampton Wanderers FC', 'Burnley FC', 'Leeds United FC', 'Al Hilal FC', 'Sunderland AFC', 'Al Nassr FC', 'Al Ittihad Club', 'Al Ahli FC', 'Al Shabab FC', 'Shabab Al Ahli Club', 'Al-Qadsiah Al Khubar', 'Al Sadd SC', 'Al Wasl Club', 'Sharjah FC', 'Al Wahda FC', 'Al Ain FC', 'Al Duhail SC', 'Al Jazira Club', 'Al Nasr SC', 'Al Rayyan SC', 'Ajman Club', 'Al Orobah FC', 'Al Gharafa SC', 'Al Riyadh SC', 'Al Wehda FC', 'Al Ittihad Kalba', 'Dibba FC', 'Al Bataeh Club', 'Khorfakkan Club', 'Al Dhafra FC', 'Bani Yas Club', 'Al Ahli SC (Doha)', 'Qatar SC', 'Al Orooba', 'Dibba Al Hisn SC', 'Emirates Club', 'Hatta Club']


    clubs_selection = mo.ui.multiselect(clubs,label="Clubs", value=selection_clubs)

    power_rankings_selection = mo.hstack([type_ranking,clubs_selection,club_highlight], justify="center")
    return club_highlight, clubs_selection, power_rankings_selection


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <span class="custom-title">DATA</span>
    <div class="ptext">
    The analysis integrates multiple data providers to ensure comprehensive coverage and cross-validation:<br><br>

    - <b>Opta Sports:</b> Power rankings, match statistics, and performance analytics<br>

    - <b>Transfermarkt:</b> Market valuations, transfer activity, and squad composition data<br>

    - <b>Sportsmonks:</b> Supplementary league and match data<br>

    - <b>Additional Sources:</b> Confederation records and financial disclosures<br><br>

     </div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <span class="custom-title">ADVANCED METRICS IN DEVELOPMENT</span>
    <div class="ptext">To support comprehensive assessment and forecasting of league development initiatives and competition restructuring, an expanded metrics framework is being implemented. These advanced measures capture multiple dimensions of competitive appeal: competitive balance (uncertainty of outcome), competitive intensity (stakeless matches), match importance, and quality determined by team and player standards.</div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div class="ptext">
    <b>Outcome Uncertainty:</b> Measures the difference in winning probabilities between opposing teams prior to match kickoff. Research demonstrates that uncertainty regarding match winners significantly influences spectator interest and engagement.<br><br>

    <b>Stakeless Match Analysis:</b> Quantifies matches where competitive stakes are diminished or absent. A match is classified as weakly stakeless when one team's advancement prospects are unaffected by the result, and strongly stakeless when both teams face no meaningful consequences. Stakes are defined by whether results influence progression to superior tournament stages—indifference occurs when the points gap between a team and the nearest position with different stakes exceeds remaining obtainable points.<br></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div class="ptext">
        <b>Recurrence Ratio of Top Positions:</b> Tracks variation in team identity occupying top standings across seasons, measuring competitive openness and preventing entrenched hierarchies.<br><br>

     <b>Competition for Survival:</b> Quantifies the absolute points gap between teams facing relegation and those achieving safety, measuring the intensity of relegation battles.<br><br>

     <b>Herfindahl Index of Competitive Balance (HICB):</b> Industry-standard measure adapted from HHI, calculated as (HHI / (1/N)) × 100, where HHI equals the sum of squared points shares for each club and N represents total teams. This normalized measure enables cross-league comparison regardless of league size.<br></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div class="ptext">
        <b>Relative Standard Deviation:</b> Measures dispersion in performance metrics relative to the mean, providing scale-independent competitive balance assessment.<br><br>

     <b>Tournament Suspense: </b> Captures uncertainty regarding tournament outcomes including relegation battles, qualification for international competitions, and championship races, measuring sustained competitive interest throughout the season.<br><br>

     <b>Expected Match Entropy:</b> Quantifies match decisiveness based on information-theoretic uncertainty measures, identifying pivotal encounters that significantly affect tournament outcomes.<br></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div class="ptext">
        <b> Match Importance Index:</b>  Building on Schilling's (1994) framework and extended by Lahvička (2015) to account for draws, this measure calculates importance as the probability differential of achieving specific outcomes (championship, European qualification, relegation avoidance) between winning and losing a given match, conditional on historical results.
    <br><br>

    These metrics will be systematically implemented, monitored, and utilized for ongoing assessment and forecasting of league development projects, enabling data-driven evaluation of how competition structure modifications influence spectator appeal and competitive dynamics.<br><br>

     </div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <span class="custom-title">STRATEGIC PRIORITIES</span>
    <div class="ptext">
    <b>Recommended Next Steps</b><br><br>
    <b>Transition to Diagnostic Analysis:</b> Move beyond descriptive metrics to causal analysis identifying specific drivers of competitive outcomes and attractiveness factors.<br>

    <b>Advanced Metrics Implementation:</b> Operationalize the expanded framework including outcome uncertainty measures, stakeless match tracking, match importance calculations, and entropy-based decisiveness metrics to enable sophisticated competition structure evaluation.<br>

    <b>Metric Expansion:</b> Integrate financial metrics (club budgets, revenue streams, wage expenditure) to provide fuller resource-performance context alongside existing market value analysis.<br>

    <b>Fan Engagement Integration:</b> Incorporate attendance figures, broadcast viewership, digital engagement metrics, and sentiment analysis to quantify attractiveness impact and measure effectiveness of marketing and fan engagement initiatives.<br>

    <b>Policy Impact Assessment:</b> Conduct retrospective analysis evaluating how implemented regulatory policies (squad composition rules, financial regulations, competition format changes) have influenced league competitiveness and attractiveness metrics.<br>

    <b>Predictive Policy Modeling:</b> Examine case studies from peer leagues to forecast potential impacts of proposed regulatory changes and structural initiatives, utilizing comparative analysis and the advanced metrics framework to inform evidence-based decision-making on competition restructuring and development projects.<br><br><br></div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ...
    """).style({"color":"#fff"})
    return


@app.cell(hide_code=True)
def _():
    import marimo as mo

    from deltalake import DeltaTable

    import logging
    import time
    import os

    from datetime import datetime, timedelta
    import json
    import hashlib
    from urllib.parse import urlencode
    from pathlib import Path

    from dataclasses import dataclass
    from typing import List, Dict

    import numpy as np
    import matplotlib.pyplot as plt

    import pandas as pd

    import plotly.graph_objects as go
    import plotly.express as px

    import warnings
    warnings.filterwarnings('ignore')


    from plotly.subplots import make_subplots

    from pathlib import Path

    from utils.utils import fuzzy_merge,normalize_name,normalized_hhi,gini_coefficient,transform_names

    import utils.utils as utils

    from plotting.main import over_under_performance_highlight ,over_under_performance_plot, plot_competition_country_bars_highlight_line,plot_leagues_market_value,competitive_balance_plot,plot_gini_hhi_quadrants, plot_confederation_league_rankings, plot_global_league_rankings,plot_club_rankings,plot_global_league_rankings_faceted_highlight,plot_global_league_rankings_faceted,html_table_ranking,render_html_table,plot_scatter_value
    return (
        DeltaTable,
        competitive_balance_plot,
        fuzzy_merge,
        gini_coefficient,
        html_table_ranking,
        mo,
        normalized_hhi,
        over_under_performance_highlight,
        over_under_performance_plot,
        pd,
        plot_club_rankings,
        plot_competition_country_bars_highlight_line,
        plot_confederation_league_rankings,
        plot_gini_hhi_quadrants,
        plot_global_league_rankings,
        plot_global_league_rankings_faceted_highlight,
        plot_leagues_market_value,
        plot_scatter_value,
        transform_names,
        utils,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <style>

    .containercentered {
      display: flex;
      justify-content: space-around; /* horizontal */
      align-items: center;     /* vertical */
          /* fill the viewport */
        padding: 4em 0.2em 4em 1em;
    }

    .centered {
      background: lightcoral;
      padding: 1em 2em;
    }

    .top-font {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 28px;
        font-weight: 800;
        padding: 2em 2em 2em 0.2em;
        color: #213C76;
        text-wrap: nowrap;
        text-align: left;
    }
    .custom-font {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 20px;
        font-weight: 800;
        padding: 1em 2em 0em 1.1em;
        color: #213C76;
        text-wrap: nowrap;
    }

    .subtitle-font {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 14px;
        font-weight: 700;
        color: grey;
        padding: 0em 2em 1em 2em;
        text-wrap: nowrap;
    }

    .custom-title {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 20px;
        font-weight: 800;
        padding: 1em 2em 0em 1.1em;
        color: #c1ae79;
        text-wrap: nowrap;
    }

    .text {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 18px;
        font-weight: 900;
        color: rgb(177, 88, 88);
        padding: 0em 2em 1em 2em;
        text-wrap: nowrap;
    }

    .ptext {
        font-family: 'HouschkaPro', sans-serif !important;
        font-size: 14px;
        font-weight: 400;
        color: #4f4f4f;
        padding: 0.1em 3em 0.1em 3em;
        text-wrap: pretty;

    }
    </style>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    opta_src = (
        "assets/images/Opta_by_Stats_Perform_Logo.png"
    )
    opta_logo = mo.image(src=opta_src, width="125px", height="35px", rounded=True)


    uaepl_src = (
        "assets/images/logos/Icon - positive@4x.png"
    )
    uaepl_logo_icon = mo.image(src=uaepl_src, width="190px", height="120px", rounded=True)


    uaepl_land_src = (
        "assets/images/logos/UAEPL Landscape- positive@4x.png"
    )
    uaepl_logo_landscape = mo.image(src=uaepl_land_src, width="190px", height="140px",)


    transfermarkt_src = (
        "assets/images/transfermarkt_logo.png"
    )
    transfermarkt_logo = mo.image(src=transfermarkt_src, width="120px", height="80px",)


    logos_uaepl_opta = mo.hstack([uaepl_logo_landscape,opta_logo], align="center", justify="center")
    return opta_logo, transfermarkt_logo, uaepl_logo_landscape


@app.cell
def _(gini_coefficient, leagues_mapping, normalized_hhi, pd, utils):
    combined_df = pd.read_csv("data/transfermarkt/standings_market_value.csv")
    combined_df["League"] = combined_df.League.replace(utils.get_mapping_dict(leagues_mapping,"transfermarkt","opta","league","name"))
    combined_df["Season"] = combined_df["Season"].apply(utils.normalize_season)

    market_value_df = combined_df.groupby(["League","Season"]).agg(
            total_market_value=("Total_Market_Value_Numeric", "sum"),
             average_market_value=("Average_Market_Value_Numeric", lambda x: round(x.mean(), 0))

    ).reset_index()

    competitive_measures = combined_df.groupby(["League","Season"]).agg(
                gini_value=("Average_Market_Value_Numeric", lambda x: round(gini_coefficient(x.values),3)),
                gini_points=("Points", lambda x: round(gini_coefficient(x.values),3)),
                hhi_points=("Average_Market_Value_Numeric", lambda x: round(normalized_hhi(x.values),3)),
                hhi_value=("Points", lambda x: round(normalized_hhi(x.values),3)),
    ).reset_index()
    return combined_df, competitive_measures, market_value_df


@app.cell
def _(clubs_logos_df, combined_df, contract_per_club, fuzzy_merge):
    market_value_24_25 = fuzzy_merge(df1=combined_df[(combined_df.League=="Pro League")&(combined_df.Season=="2024/2025")],df2=clubs_logos_df,key1="Club_x",key2="transfermarktClub", threshold=40)


    market_value_contract_value_24_25 = market_value_24_25.merge(contract_per_club, left_on="clubName",right_on="club", how="left")

    market_value_contract_value_24_25['rankDiffMarketContract']=market_value_contract_value_24_25['averageRank'] -market_value_contract_value_24_25['Market_Value_Rank'] 

    market_value_contract_value_24_25['rankDiffPointsContract'] = market_value_contract_value_24_25['averageRank'] -market_value_contract_value_24_25['Rank']

    market_value_contract_value_24_25['rankDiffMarketContractTotal']=market_value_contract_value_24_25['totalRank']-market_value_contract_value_24_25['Market_Value_Rank'] 

    market_value_contract_value_24_25['rankDiffPointsContractTotal'] = market_value_contract_value_24_25['totalRank'] -market_value_contract_value_24_25['Rank']

    value_24_25_df = market_value_contract_value_24_25[['Club_x','url','Points','Average_Market_Value_Numeric', 'Total_Market_Value_Numeric','totalCompensation', 'averageCompensation']]

    value_24_25_df = value_24_25_df.rename(columns={
        "Average_Market_Value_Numeric": "Average Market Value",
        "Total_Market_Value_Numeric": "Total Market Value",
        "totalCompensation":"Total Player Compensation",
        "averageCompensation":"Average Player Compensation",
    })
    return market_value_contract_value_24_25, value_24_25_df


@app.cell
def _(pd):
    afc_fixtures_df = pd.read_csv('data/all_afc_fixtures_df_detail.csv')
    afc_fixtures_df["home_country_name"] = afc_fixtures_df.home_country_name.replace({"South Korea":"Korea Republic"})
    afc_fixtures_df["away_country_name"] = afc_fixtures_df.away_country_name.replace({"South Korea":"Korea Republic"})
    return (afc_fixtures_df,)


@app.cell
def _(DeltaTable):
    leagues_dt = DeltaTable("data/lake/silver/sportsmonks/leagues")
    leagues_df = leagues_dt.to_pandas()
    return (leagues_df,)


@app.cell
def _(afc_fixtures_df, pd):
    # Combine both sides into one normalized dataframe
    country_stage_df = pd.concat([
        afc_fixtures_df[["fixture_id","competition_name","season_name", "type_name", "stage_name",'sort_order', "home_country_name","home_team_name"]]
            .rename(columns={"home_country_name": "country","home_team_name":"team"}),
        afc_fixtures_df[["fixture_id","competition_name","season_name", "type_name", "stage_name",'sort_order', "away_country_name","away_team_name"]]
            .rename(columns={"away_country_name": "country","away_team_name":"team"})
    ], ignore_index=True)
    return (country_stage_df,)


@app.cell
def _(country_stage_df):
    country_competition_appearances_stage_wins = (
        country_stage_df
        .groupby(["competition_name","season_name", "country"])
        .agg(
            appearances=("fixture_id", "count"),
            nr_teams=("team", "nunique"),
            points=("sort_order", "sum"),
            furthest=("sort_order", "max")
        ).assign(avg_per_stage_points_per_team=lambda df: round(df["points"] / df["nr_teams"],0),
                 avg_appearances_per_team=lambda df: round(df["appearances"] / df["nr_teams"],0)
        )
        .reset_index()
    )
    return (country_competition_appearances_stage_wins,)


@app.cell
def _():
    afc_champions_league_ids =  [1085, 1088]
    return (afc_champions_league_ids,)


@app.cell
def _(DeltaTable, confederations_map, pd):
    # Local path or remote storage URI
    competitions_table_path = "data/lake/silver/competitions"

    dt_competitions = DeltaTable(competitions_table_path)

    competitions_df = dt_competitions.to_pandas()

    # Local path or remote storage URI
    table_path = "data/lake/silver/power_rankings"

    dt = DeltaTable(table_path)

    pr_df = dt.to_pandas()

    pr_df = pd.merge(pr_df,competitions_df,left_on="leagueUuid", right_on="competitionId", how="left")

    pr_df["confederationName"] = pr_df.confederationUuid.replace(confederations_map)
    return (pr_df,)


@app.cell
def _(confederations, countries, leagues, pd, pr_df):
    df = pr_df[(pr_df.country.isin(countries.value)) &(pr_df.competitionName.isin(leagues.value))]


    df = df.groupby(['confederationName','leagueUuid', 'countryUuid', 'rankingDate','competitionId', 'competitionName', 'country']).agg({"leagueConfederationRank":"min","leagueGlobalRank":"min"}).reset_index()
    df["rankingDate"] = pd.to_datetime(df.rankingDate)

    df = df[df.confederationName.isin(confederations.value)]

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
    return (df,)


@app.cell
def _(df, html_table_ranking):
    test_table_html = html_table_ranking(df)
    return


@app.cell
def _():
    #render_html_table(summary, compact=False)
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _(utils):
    leagues_mapping = utils.load_excel("config/mappings/leagues.xlsx")
    clubs_mapping = utils.load_excel("config/mappings/clubs.xlsx")
    return clubs_mapping, leagues_mapping


@app.cell
def _():
    return


@app.cell
def _(pd, transform_names):
    contract_df = pd.read_excel("data/uaepl_data/contract_2024_2025.xlsx")
    contract_df = transform_names(contract_df,target="camel")

    contract_cols = ['club', 'category', 'teamRegistered','totalCompensationForTheSeason', 'annualisedCompensation']
    contract_df = contract_df[contract_cols]

    contract_per_club = contract_df[contract_df.teamRegistered=="First team (Professional League)"].groupby(["club"]).agg(totalCompensation=("totalCompensationForTheSeason","sum"),averageCompensation = ("totalCompensationForTheSeason","median")).reset_index().round()

    contract_per_club['totalRank'] = contract_per_club['totalCompensation'].rank(ascending=False, method='dense').astype(int)
    contract_per_club['averageRank'] = contract_per_club['averageCompensation'].rank(ascending=False, method='dense').astype(int)

    contract_per_category = contract_df[contract_df.teamRegistered=="First team (Professional League)"].groupby(["category"]).agg(totalCompensation=("totalCompensationForTheSeason","sum"),averageCompensation = ("totalCompensationForTheSeason","median")).reset_index().round()
    return (contract_per_club,)


@app.cell
def _():
    confederations_map = {"7yiwjcnhat6jo3f901h266cwl":"UEFA",
    "7yck0z0f9rlpeyatanjc1ylzp":"AFC",
    "7yfrmldo7ozpwui3n6wfcy1n9":"CONCACAF",
    "7ygvdgl31hirp07yeye1tvsut":"COMMEBOL",
    "7ye7ksf2tpqaauihjdiuqi6s5":"CAF",
    "7yhsra4rjw8luu19bqs705uc5":"OFC",
    }
    return (confederations_map,)


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
