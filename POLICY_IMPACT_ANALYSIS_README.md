# 🎯 Policy Impact Analysis Notebook - Enhanced User Guide

## Overview

The `policy_impact_analysis.py` notebook provides a comprehensive analysis of **FOUR** major UAE Pro League policy interventions:

1. **Foreign Quota Increase** (2022/23+): 4 players → 5 players
2. **Squad Size Reduction** (2023/24+): 30 players → 25 players
3. **Youth Development** (2024/25+): U21 system → U23 system  
4. **Goalkeeper Rule** (2024/25+): National-only → Resident-allowed

## 🆕 What's New in Version 2.0

### Enhanced Analyses

✅ **Foreign Quota Policy Analysis** - New comprehensive section analyzing the 4→5 foreign player increase  
✅ **Squad Composition Tracking** - Foreign vs national player utilization over time  
✅ **Policy Interaction Effects** - How foreign quota and squad size policies interact  
✅ **Staggered DiD Models** - Multi-policy difference-in-differences with proper timing  
✅ **Parallel Trends Tests** - Statistical validation of DiD assumptions  
✅ **Placebo Tests** - Specification checks for robustness  
✅ **Robustness Checks** - Testing across different control groups

### New Visualizations

- **Foreign/National Evolution Plot** - Dual subplot showing players and minutes over time
- **Policy Interaction Visualization** - Bar charts showing combined policy effects
- **Enhanced Competitiveness Trends** - All four policy markers on timeline
- **Robustness Results Tables** - Interactive tables with specification checks

## Prerequisites

### Data Requirements

Before running the notebook, ensure you have:

1. **Minutes Played Data** (Gold Layer)
   - Run `participation_etl.py` first to generate the gold layer data
   - Location: `data/lake/gold/sportsmonks/minutes_played`
   
2. **Transfermarkt Data** ✅ Available
   - Location: `data/transfermarkt/standings_market_value.csv`
   
3. **AFC Fixtures** ✅ Available
   - Location: `data/all_afc_fixtures_df_detail.csv`
   
4. **Opta Power Rankings** ✅ Available
   - Location: `data/lake/silver/power_rankings`

### Python Dependencies

All dependencies are already in `pyproject.toml`:
- marimo
- pandas
- numpy
- plotly
- deltalake
- scipy
- statsmodels

## 🚀 Quick Start

### Step 1: Prepare the Data

```bash
# Navigate to project directory
cd C:\Users\daniel.nunes\code\league_analysis_app2

# Run the ETL to create minutes_played gold layer
marimo edit participation_etl.py
# Execute all cells to generate the data
```

### Step 2: Launch the Policy Impact Analysis

```bash
# Open in edit mode (interactive)
marimo edit policy_impact_analysis.py

# Or run in presentation mode
marimo run policy_impact_analysis.py
```

### Step 3: Access the Dashboard

The notebook will open in your browser at `http://localhost:2718` (or similar port).

## 📊 Notebook Structure

### Section 1: Policy Timeline
- **NEW**: Visual timeline of all **FOUR** policy interventions
- Season-by-season policy flags for each intervention

### Section 2: Data Loading
- Automatic data loading with availability checks
- Clear status indicators for each data source

### Section 3: Participation Impact Analysis

#### 1A. **NEW** - Foreign Quota Increase Impact (4→5)
- **Metrics**: Foreign/national players used, minutes share by nationality
- **Visualization**: Dual subplot evolution (players + minutes) with policy markers
- **Key Finding**: Change in foreign player utilization and national player displacement

#### 1B. U23 Policy Impact
- **Metrics**: Minutes share, unique players, starter percentage
- **Visualization**: Bar chart showing before/after comparison
- **Key Finding**: % change in U23 participation

#### 1C. Goalkeeper Residency Rule
- **Metrics**: GK minutes by nationality status
- **Visualization**: Stacked bar chart (National vs Foreign)
- **Key Finding**: Impact on national GK development

#### 1D. Squad Size Reduction
- **Metrics**: Average players used per team
- **Visualization**: Line chart with 25-player limit marker
- **Key Finding**: Actual vs policy limit compliance

#### 1E. **NEW** - Policy Interaction Analysis
- **Metrics**: Combined effects of foreign quota + squad size
- **Visualization**: Grouped bar chart by policy period
- **Key Finding**: Whether clubs prioritized foreign slots when rosters shrunk

### Section 4: Competitiveness Impact Analysis
- **Metrics**: Gini coefficient, HHI (normalized), title race gap
- **Visualization**: Dual subplot trends with **ALL FOUR** policy markers
- **Key Finding**: Change in competitive balance for each policy

### Section 5: Performance Impact Analysis

#### 5A. AFC Continental Performance
- **Metrics**: Average stage points per team
- **Visualization**: Grouped bar chart (UAE vs peers)
- **Key Finding**: UAE performance trajectory

#### 5B. Opta Power Rankings
- **Metrics**: AFC rank, Global rank
- **Visualization**: Dual-axis time series
- **Key Finding**: Ranking momentum

### Section 6: **NEW** - Enhanced Statistical Analysis

#### 6A. Multi-Policy Difference-in-Differences
- **Method**: Staggered DiD with time-varying treatment
- **Policies**: Foreign Quota (2022/23), Squad Size (2023/24), U23 (2024/25)
- **Output**: Policy-specific coefficient estimates with significance levels

#### 6B. Parallel Trends Tests
- **Purpose**: Validate DiD assumptions
- **Test**: Treatment×Time interaction should be non-significant
- **Output**: ✅ Valid or ⚠️ Violated with interpretation

#### 6C. Placebo Tests
- **Purpose**: Rule out spurious findings
- **Test**: DiD with fake policy date should find no effect
- **Output**: ✅ Passed or ⚠️ Failed with specification concerns

#### 6D. Robustness Checks
- **Tests**: Different control groups (Gulf leagues, East Asian, All peers)
- **Output**: Interactive table showing consistency across specifications

### Section 7: Interactive Dashboard
- **Policy Selector**: Focus on specific intervention
- **Metric Selector**: Filter by category
- **League Selector**: Multi-select peer comparisons

### Section 8: Executive Summary
- **NEW**: Comprehensive summary including foreign quota impact
- Policy-by-policy statistical significance assessment
- Data-driven recommendations with interaction effects

## 📈 Interpreting the Results

### NEW: Foreign Quota Analysis

**Foreign Players:**
- ↑ Increase = Policy working as intended (more foreign utilization)
- → Stable = No change despite policy change (need investigation)

**National Players:**
- ↓ Decrease = Potential displacement by foreign players
- → Stable = No displacement effect

**Interaction with Squad Size:**
- Compare FQ:4/SS:30 → FQ:5/SS:25 periods
- Did clubs maintain national players when both policies changed?

### Participation Metrics

**U23 Minutes Share**
- ↑ Increase = More youth participation (positive outcome)
- ↓ Decrease = Less youth participation (review needed)

**GK Diversity (National %)**
- ↓ Decrease = Residents being used (policy working)
- → Stable = No change in GK pool

**Squad Size**
- Target: ~25 players used per team
- >25 = Potential non-compliance or exceptions
- <25 = Tight squad management

### Competitiveness Metrics

**Gini Coefficient**
- Range: 0 (perfect equality) to 1 (complete inequality)
- ↓ Decrease = Improved competitive balance
- ↑ Increase = More dominance by top clubs

**HHI (Normalized)**
- Range: 0 (high competition) to 1 (monopoly)
- ↓ Decrease = More competitive league
- ↑ Increase = Concentration among few teams

### NEW: Statistical Validity Indicators

**Parallel Trends Test**
- ✅ p>0.05 = DiD assumption holds (results credible)
- ⚠️ p<0.05 = DiD assumption violated (results may be biased)

**Placebo Test**
- ✅ p>0.05 = No false positives (specification correct)
- ⚠️ p<0.05 = Model finds effects when it shouldn't (specification flawed)

**Robustness Checks**
- ✓ across multiple control groups = Robust finding
- ✗ varying signs/significance = Fragile result

### Performance Metrics

**AFC Stage Points**
- Higher = Teams progressing further in competition
- Compare with Saudi Arabia, Qatar, Japan, Korea

**Opta Power Rankings**
- Lower rank number = Better ranking
- AFC Rank: Position within Asia
- Global Rank: Position worldwide

### Statistical Significance

**DiD Analysis Results**
- `***` p<0.01 = Highly significant
- `**` p<0.05 = Significant
- `*` p<0.1 = Marginally significant
- `ns` = Not statistically significant

## 🆕 Enhanced Features Guide

### Foreign Quota Analysis Workflow

1. **Navigate to Section 1A** in the notebook
2. **Review the dual subplot**: Top shows players used, bottom shows minutes share
3. **Check policy markers**: Red dashed lines at 2022/23 (FQ:5) and 2023/24 (SS:25)
4. **Examine reference lines**: Green (5 foreign limit), Orange (4 foreign limit)
5. **Read the impact summary**: Shows before/after changes for both foreign and national players

### Policy Interaction Analysis

1. **Navigate to Section 1E**
2. **Review the interaction table**: Shows metrics for each policy combination
3. **Interpret periods**:
   - FQ:4, SS:30 = Baseline (pre-2022/23)
   - FQ:5, SS:30 = Foreign quota only (2022/23)
   - FQ:5, SS:25 = Both policies (2023/24+)
4. **Look for patterns**: Did foreign players maintain share when squad shrunk?

### Statistical Validation Workflow

1. **Run Staggered DiD** (Section 6A)
   - Check R-squared and number of observations
   - Review policy-specific coefficients
   - Note significance levels

2. **Validate with Parallel Trends** (Section 6B)
   - ✅ If valid: DiD results are credible
   - ⚠️ If violated: Interpret DiD with caution

3. **Confirm with Placebo Test** (Section 6C)
   - ✅ If passed: Specification is sound
   - ⚠️ If failed: Consider alternative models

4. **Check Robustness** (Section 6D)
   - Review consistency across control groups
   - Look for similar effects and significance

## 🔧 Customization

### Adding More Peer Leagues

Edit the `peer_leagues` list:
```python
peer_leagues = ["Saudi League", "Stars League", "J1 League", "K League 1", "Chinese Super League"]
```

### Changing Policy Seasons

Update the `policy_timeline` DataFrame with different intervention dates.

### Adding Control Variables

Enhance DiD models with additional controls:
```python
formula = f'{metric} ~ treatment + post + treatment_post + market_value + num_teams'
```

## 📋 Expected Outputs

### For Complete Data (2020-2025)

1. **Foreign Quota Policy**: 
   - Clear before/after comparison (2021/22 vs 2022/23+)
   - Impact on both foreign and national player utilization
   - Statistical significance from DiD with 3+ seasons
   
2. **Squad Size Policy**:
   - Convergence to 25-player limit
   - Impact on minutes concentration
   - Interaction with foreign quota
   
3. **U23 Policy**: 
   - Baseline established (if 2024/25 complete)
   - Comparison with peer leagues
   
4. **GK Policy**:
   - Shift in nationality distribution (if 2024/25 complete)
   - Resident GK adoption rate
   
5. **Statistical Validity**:
   - Parallel trends test results for each policy
   - Placebo test outcomes
   - Robustness across specifications

### For Partial Data (2024/25 incomplete)

- Full analysis for Foreign Quota (3 seasons) and Squad Size (2 seasons)
- Baseline established for U23 and GK policies
- DiD results for foreign quota and squad size only
- Trend indicators for performance metrics

## 🐛 Troubleshooting

### "Data not available" Messages

**Problem**: Gold layer minutes_played doesn't exist

**Solution**:
```bash
marimo edit participation_etl.py
# Execute all cells to create the data
```

### "Foreign quota impact data not yet available"

**Reason**: Minutes data doesn't have nat_status column or league name mismatch

**Action**: 
- Verify `nat_status` column exists in minutes_df
- Check league name is exactly "Pro League" (case-sensitive)

### DiD Shows "Insufficient variation"

**Reason**: Not enough post-policy data or control group too small

**Action**: 
- Ensure at least 2 seasons post-policy
- Add more peer leagues to control group
- Check that policy flags are correct

### Parallel Trends Test Fails

**Implication**: DiD results may be biased

**Action**:
- Try different pre-period windows
- Consider alternative control groups
- Add control variables to model
- Use alternative identification strategies

## 💡 Tips for Analysis

### 1. Policy Timing Considerations

**Foreign Quota (2022/23)**
- Full 3 seasons of data (2022/23, 2023/24, 2024/25)
- Most robust for statistical analysis
- Can test parallel trends with 2020/21-2021/22

**Squad Size (2023/24)**
- Two full seasons (2023/24, 2024/25)
- Adequate for DiD but less precision
- Confounded with foreign quota after 2022/23

### 2. Interaction Effect Interpretation

When both policies are active (2023/24+):
- **Additive effect**: Each policy has independent impact
- **Synergistic effect**: Combined impact > sum of individual effects
- **Offsetting effect**: Policies partially cancel each other

Look for evidence in the policy interaction table (Section 1E)

### 3. Club-Level Heterogeneity

Some clubs may respond differently:
- Large clubs may quickly use full 5 foreign quota
- Small clubs may not have resources for 5 quality foreign players
- Consider adding club-level analysis for deeper insights

### 4. Seasonal Timing Issues

For 2024/25 data:
- If season incomplete, use `season_cutoff` parameter
- Compare equivalent time periods across seasons
- Note partial season effects in interpretation

### 5. Control Group Selection

**Best practices:**
- Use leagues with similar characteristics (Gulf leagues)
- Exclude leagues with concurrent major policy changes
- Test robustness with different control groups

## 📊 Exporting Results

### Screenshots
Use browser tools or marimo's export features

### Data Tables
Export DataFrames to Excel:
```python
foreign_quota_impact.to_excel('foreign_quota_results.xlsx', index=False)
staggered_did_results['gini_points']['policy_effects'].to_excel('did_results.xlsx')
```

### Figures
Save Plotly figures as PNG/HTML:
```python
composition_fig.write_image('foreign_national_evolution.png', width=1200, height=700)
composition_fig.write_html('foreign_national_evolution.html')
```

### Statistical Output
Save model summaries:
```python
with open('did_model_summary.txt', 'w') as f:
    f.write(staggered_did_results['gini_points']['model'].summary().as_text())
```

## 📚 References

### Methodological Papers
- Card & Krueger (1994): Minimum Wages and Employment - DiD methodology
- Angrist & Pischke (2008): Mostly Harmless Econometrics
- Athey & Imbens (2022): Design-based Analysis in Difference-in-Differences Settings with Staggered Adoption

### Sports Policy Analysis
- Szymanski (2003): The Economic Design of Sporting Contests
- Fort & Quirk (1995): Cross-subsidization, Incentives, and Outcomes in Professional Team Sports Leagues
- Késenne (2000): The Impact of Salary Caps in Professional Team Sports

### Competitive Balance Metrics
- Humphreys (2002): Alternative Measures of Competitive Balance in Sports Leagues
- Owen et al. (2007): Competitive Balance Measures in Sports Leagues
- Groot (2008): Dynamic effects of dominating teams on competitive balance in European soccer

### Foreign Player Quotas
- Frick (2009): Globalization and Factor Mobility: The Impact of the Bosman-Ruling on Player Migration in Professional Soccer
- Berlemann et al. (2014): The Effectiveness of FIFA's Foreign Player Quota

## 🤝 Support

For questions or issues:
1. Check data availability in Section 2
2. Review troubleshooting guide above
3. Examine error messages in notebook cells
4. Verify data formats match expected structure

## 🔄 Future Enhancements

Planned additions:
- [ ] Match importance index implementation
- [ ] Stakeless match percentage calculation
- [ ] Event study plots around policy timing
- [ ] Synthetic control method as robustness check
- [ ] Club-level heterogeneous effects analysis
- [ ] PDF report generation with key findings
- [ ] Automated monthly updates
- [ ] Mobile-responsive layouts
- [ ] Integration with real-time data feeds

## 📝 Version History

**Version 2.0** (Current)
- Added foreign quota policy analysis (4→5)
- Enhanced statistical analysis (parallel trends, placebo, robustness)
- Policy interaction analysis
- Foreign/national player tracking
- Staggered DiD implementation

**Version 1.0**
- Initial release with 3 policies
- Basic DiD analysis
- Participation and competitiveness metrics

---

**Last Updated**: November 2025  
**Notebook Version**: 2.0  
**Marimo Version**: 0.17.7+

## 🎯 Key Takeaways

1. **Four policies analyzed**: Foreign Quota (2022/23), Squad Size (2023/24), U23 (2024/25), GK Residency (2024/25)

2. **Enhanced statistical rigor**: Parallel trends tests, placebo tests, robustness checks ensure credible results

3. **Policy interactions matter**: Foreign quota + squad size effects must be analyzed together

4. **Foreign quota fully analyzable**: With 3 seasons of data (2022/23-2024/25)

5. **Validation is crucial**: Always check parallel trends and run placebo tests before trusting DiD results

For the most accurate analysis, ensure complete season data and run all statistical validation checks!
