import marimo

__generated_with = "0.17.7"
app = marimo.App(
    width="medium",
    css_file="custom.css",
    html_head_file="head.html",
)


@app.cell(hide_code=True)
def _():
    import marimo as mo

    menu = mo.nav_menu(
        {
            "/": "Home",
             "/league-performance": "League Benchmarking",
       
            "/analysis": "Policy Impact Analysis",
            "/participation": "Participation Analysis",
        }
    )



    uaepl_src = (
        "assets/images/logos/Icon - positive@4x.png"
    )
    uaepl_logo_icon = mo.image(src=uaepl_src, width="190px", height="120px", rounded=True)


    uaepl_land_src = (
        "assets/images/logos/UAEPL Landscape- positive@4x.png"
    )
    uaepl_logo_landscape = mo.image(src=uaepl_land_src, width="190px", height="140px",)
    menu

    return mo, uaepl_logo_icon


@app.cell(hide_code=True)
def _(mo, uaepl_logo_icon):
    mo.md(f"""
    <br>

    <span style="justify-items: center">{uaepl_logo_icon.style()}</span>
    # UAE PRO LEAGUE TECHNICAL DEVELOPMENT FRAMEWORK

    <div class="ptext">
    Comprehensive analytical framework for evaluating league competitiveness, attractiveness, and performance outcomes through data-driven insights and policy impact assessment.
    </div>

    <br><hr style="border: 1px solid #e0e0e0; margin: 2em 0;"><br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🎯 OBJECTIVES OF TECHNICAL DEVELOPMENT

    <div class="ptext">
    The technical development strategy focuses on two primary objectives that drive league enhancement and national team competitiveness:
    </div>

    <br>

    <div style="background-color: #f0f7ff; padding: 1.5em; border-left: 4px solid #213C76; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">1. League Enhancement</b><br>
    • Enhance the league's <b>competitiveness</b> and <b>attractiveness</b><br>
    • Improve club results in <b>international competitions</b><br>
    • Strengthen the league's regional and global positioning<br><br>

    <b style="color: #213C76; font-size: 15px;">2. National Team Development</b><br>
    • Strengthen and expand meaningful <b>competitive opportunities</b><br>
    • Develop players eligible for <b>national team selection</b><br>
    • Create pathways for talent progression and exposure<br>
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔍 KEY AREAS OF FOCUS

    <div class="ptext">
    Three strategic pillars underpin the technical development approach, each addressing critical components of league quality and player development:
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5em; margin: 1.5em 0;">

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <h3 style="color: #213C76; margin-top: 0;">⚽ Game Quality</h3>
    <div class="ptext">
    Evaluating competitive standards across league matches through:<br><br>
    • Match intensity and tempo<br>
    • Tactical sophistication<br>
    • Technical execution levels<br>
    • Entertainment value metrics<br>
    </div>
    </div>

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <h3 style="color: #213C76; margin-top: 0;">👥 Player Quality</h3>
    <div class="ptext">
    Assessing technical and tactical caliber of participants:<br><br>
    • Technical proficiency standards<br>
    • Tactical awareness and execution<br>
    • Physical and athletic capabilities<br>
    • Decision-making quality<br>
    </div>
    </div>

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <h3 style="color: #213C76; margin-top: 0;">🎓 Coaching Excellence</h3>
    <div class="ptext">
    Examining expertise and developmental impact:<br><br>
    • Coaching credentials and licenses<br>
    • Tactical innovation and adaptability<br>
    • Player development outcomes<br>
    • Technical staff capabilities<br>
    </div>
    </div>

    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    ## 📊 EVALUATION OF IMPLEMENTED AND PROPOSED POLICIES

    <div class="ptext">
    Systematic assessment of policy interventions through comprehensive metrics tracking competitive balance, performance outcomes, and developmental impact.
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 📈 Areas and Metrics Reviewed

    <br>

    <div style="background-color: #fff9e6; padding: 1.5em; border-left: 4px solid #c1ae79; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">League Competitiveness and Attractiveness</b><br><br>

    <b>Competitive Balance Metrics:</b><br>
    • <b>Gini Coefficient</b>: Measures inequality in points/resource distribution<br>
    • <b>Herfindahl-Hirschman Index (HHI)</b>: Quantifies market concentration<br>
    • <b>Match Importance Indices</b>: Tracks significance of individual matches<br>
    • <b>Tournament Suspense</b>: Measures outcome uncertainty throughout season<br><br>

    <b>Commercial and Market Indicators:</b><br>
    • Fan engagement and attendance metrics<br>
    • Commercial revenue streams<br>
    • Aggregated club market valuations<br>
    • Media rights and broadcast reach<br>
    </div>

    <br>

    <div style="background-color: #f0f7ff; padding: 1.5em; border-left: 4px solid #213C76; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">Club Performance Internationally</b><br><br>

    <b>AFC Competition Results:</b><br>
    • AFC Champions League progression and success rates<br>
    • Stage advancement metrics and points accumulated<br>
    • Head-to-head records against regional peers<br><br>

    <b>Global Rankings:</b><br>
    • <b>Opta Power Rankings</b>: Confederation and global league standings<br>
    • Club-level rankings within AFC and worldwide<br>
    • Temporal evolution and ranking trajectories<br>
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### ✅ Policies Implemented

    <div class="ptext">
    Recent policy interventions designed to optimize squad composition, enhance competitive balance, and strengthen youth development pathways:
    </div>

    <br>

    <div style="background-color: #e8f5e9; padding: 1.5em; border-left: 4px solid #4caf50; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76;">1. Squad Size Reduction</b><br>
    • From <b>30 players</b> to <b>25 players</b> (2023/24 season)<br>
    • Objective: Streamline rosters, increase player utilization efficiency<br><br>

    <b style="color: #213C76;">2. Foreign Player Quota Adjustment</b><br>
    • Increased from <b>4</b> to <b>5 foreign players</b> (2022/23 season)<br>
    • Reallocation of quotas for foreign, resident, and local players<br>
    • Objective: Balance competitive quality with national player development<br><br>

    <b style="color: #213C76;">3. Youth Development Age Expansion</b><br>
    • Change from <b>U21</b> to <b>U23</b> eligibility (2024/25 season)<br>
    • Objective: Expand development opportunities for emerging national talent<br><br>

    <b style="color: #213C76;">4. Goalkeeper Residency Rule</b><br>
    • Residents allowed as goalkeepers (2024/25 season)<br>
    • Objective: Increase goalkeeper diversity and competition<br>
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 🔬 Policy Topics Under Consideration

    <div class="ptext">
    Advanced structural reforms being evaluated for potential implementation to enhance player quality and competitive standards:
    </div>

    <br>

    <div style="background-color: #fff3e0; padding: 1.5em; border-left: 4px solid #ff9800; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">Competition Format Restructuring</b><br><br>

    <b>Structural Modifications:</b><br>
    • Optimal competition formats for club and player development<br>
    • Season length and fixture density optimization<br>
    • Playoff and tournament structure alternatives<br><br>

    <b>B Team Integration:</b><br>
    • Evaluation of B Teams in competition pyramid<br>
    • Assessment of developmental impact on player quality<br>
    • Analysis of pathways from academy to first team<br>
    • Competitive exposure for emerging talents<br><br>

    <b>Quota Policy Refinement:</b><br>
    • Effects on national team player pool depth and quality<br>
    • Balance between recruitment and development pathways<br>
    • Impact on player progression and opportunity<br>
    • Optimization for both short-term competitiveness and long-term development<br>
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    ## ❓ KEY ANALYTICAL QUESTIONS

    <div class="ptext">
    Critical research questions driving the analytical framework and informing evidence-based policy recommendations:
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <div style="background-color: #f3e5f5; padding: 1.5em; border-left: 4px solid #9c27b0; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">1. League Structure Impact on National Team Talent Pool</b><br><br>

    <i>Research Question:</i><br>
    Which specific league structures and mechanisms have impacted the pool and pathways for national team-relevant talent?<br><br>

    <b>Sub-questions:</b><br>
    • To what extent have local and resident player opportunities expanded within a competitive environment?<br>
    • How have changes to competition structures affected the football development pyramid?<br>
    • What is the relationship between league competitiveness and national team player quality?<br>
    • Are development pathways producing sufficient depth in the national team pool?<br>
    </div>

    <br>

    <div style="background-color: #e1f5fe; padding: 1.5em; border-left: 4px solid #03a9f4; margin: 1.5em 0; border-radius: 4px;">

    <b style="color: #213C76; font-size: 15px;">2. Player Quality Assessment Methodology</b><br><br>

    <i>Research Question:</i><br>
    What methods have proven effective in evaluating player quality across local, foreign, and resident groups?<br><br>

    <b>Considerations:</b><br>
    • How do we account for varying playing backgrounds and career stages?<br>
    • What metrics best capture technical, tactical, physical, and mental qualities?<br>
    • How can we differentiate between individual quality and team context effects?<br>
    • What benchmarks should be used for international comparisons?<br>
    </div>

    <br>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <br><hr style="border: 2px solid #213C76; margin: 3em 0;"><br>

    ## 📁 ANALYTICAL REPORTS

    <div class="ptext">
    Explore comprehensive analytical reports addressing specific aspects of league performance, policy impact, and competitive benchmarking:
    </div>

    <br>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5em; margin: 1.5em 0;">

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); cursor: pointer; transition: transform 0.2s;">
    <h3 style="color: #213C76; margin-top: 0;">📊 Participation Analysis</h3>
    <div class="ptext">
    Comprehensive analysis of player participation patterns across nationality, age groups, and positions.<br><br>
    <a href="/participation" style="color: #213C76; text-decoration: none; font-weight: bold;">→ View Report</a>
    </div>
    </div>

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); cursor: pointer; transition: transform 0.2s;">
    <h3 style="color: #213C76; margin-top: 0;">🎯 Policy Impact Analysis</h3>
    <div class="ptext">
    Statistical evaluation of implemented policies on participation, competitiveness, and performance outcomes.<br><br>
    <a href="/analysis" style="color: #213C76; text-decoration: none; font-weight: bold;">→ View Report</a>
    </div>
    </div>

    <div style="background-color: #ffffff; padding: 1.5em; border: 2px solid #213C76; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); cursor: pointer; transition: transform 0.2s;">
    <h3 style="color: #213C76; margin-top: 0;">🏆 League Benchmarking</h3>
    <div class="ptext">
    Comparative assessment against regional peer leagues using power rankings, competitive balance, and performance metrics.<br><br>
    <a href="/league-performance" style="color: #213C76; text-decoration: none; font-weight: bold;">→ View Report</a>
    </div>
    </div>

    </div>

    <br><br>
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
