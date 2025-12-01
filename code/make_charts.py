from pathlib import Path      # well it Use pathlib Path for covenient and  cross platform file path ad stuff
import pandas as pd     # it usees Pandas for data handlig
import plotly.express as px     # it usese Plotly Expess for creting intective chart
    # this  Set up project path and stuff 
BASE = Path(__file__).resolve().parents[1]     # it BASE eqauallys  project root folder one level above the code foldr
CLEAN = BASE / "data_clean"      # CLEAN eqaualls  folder where the cleaned CSV dataset is store
FIGS = BASE / "figures"    # this is  FIGS equally  folder where charts HTML and  PNG will be sav
FIGS.mkdir(exist_ok=True)     # it mMake sure the figures folder exit


# well this  Load clean dataset and keep only European counries

df = pd.read_csv(CLEAN / "alcohol_smoking_life_2000_latest.csv")     # this  Read the cleaned and  merged dataset created earlir
    # this is the List of ISO3 codes for Euopean countries that we want to kep
EUROPE_ISO3 = [
    "ALB", "AND", "AUT", "BEL", "BGR", "BIH", "BLR", "CHE", "CYP", "CZE",
    "DEU", "DNK", "ESP", "EST", "FIN", "FRA", "GBR", "GRC", "HRV", "HUN",
    "IRL", "ISL", "ITA", "LIE", "LTU", "LUX", "LVA", "MDA", "MKD", "MLT",
    "MNE", "NLD", "NOR", "POL", "PRT", "ROU", "RUS", "SMR", "SRB", "SVK",
    "SVN", "SWE", "TUR", "UKR", "MCO", "VAT"
]

df = df[df["iso3"].isin(EUROPE_ISO3)].copy()     # this  Filter the dta to only include rows where iso3 is in the Erope l
      # this is to Get the minimum and maxim=m year in the filtred datas
year_min = int(df["year"].min())
year_max = int(df["year"].max())

print(df.head())     # this will Print a prevew and sumary to check the dat
print(f"European rows: {len(df)}  years: {year_min}-{year_max}")       # it Print where the files wer savd


# this is Helper to save figures and stuff

def save(fig, name: str):
    html_path = FIGS / f"{name}.html"     # it Builds full paths for HTML and PNG outpt and stuff
    png_path = FIGS / f"{name}.png"        # what it does is it Save inteactive HTML file with plotly.js loaded from CD
    fig.write_html(html_path, include_plotlyjs="cdn")
    fig.write_image(png_path)           # this Save static PNG image needs kaleido installd
    print(f"Saved {name} -> {html_path}, {png_path}")


#  Alcohol vs life expectancy  and Europe
fig1 = px.scatter(
    df,
    x="alcohol_litres",       # this is x axis  litres of alcohol per adut
    y="life_expectancy_years",     # this is  y axis life expectacy at birt
    color="country",     #this is  colour points by country nam
    hover_name="country",     # yhid how country name on hovr
    hover_data=["year"],   # this also show year on hovr
    title=f"Alcohol vs Life Expectancy in Europe ({year_min}–{year_max})"
)
save(fig1, "scatter_alcohol_lifeexp")

#  Tobacco vs life expectancy
fig2 = px.scatter(
    df,
    x="tobacco_prev_pct",     # this x axis  % of adults who smok
    y="life_expectancy_years",      # this yaxis life expectany
    color="year",     # this is  colour points by year gradient over t
    hover_name="country",
    title=f"Tobacco vs Life Expectancy in Europe ({year_min}–{year_max})"
)
save(fig2, "scatter_tobacco_lifeexp")

#  Lifestyle risk index vs life expectany
fig3 = px.scatter(
    df,
    x="lifestyle_risk_index",     # this x axis combined alcohol smoking risk scor
    y="life_expectancy_years",     # y axis life expectany
    color="year",      # this colour by year agan
    hover_name="country",
    title=f"Lifestyle Risk Index vs Life Expectancy in Europe ({year_min}–{year_max})"
)
save(fig3, "scatter_risk_lifeexp")

# Alcohol vs alcohol related deaths
fig4 = px.scatter(
    df,
    x="alcohol_litres",      # x axis  alcohol consumptin
    y="alcohol_disease_rate",        # y axis  alcohol-attributable death rat
    color="year",  # this is colour by yer
    hover_name="country",
    title=f"Alcohol vs Alcohol-related Deaths in Europe ({year_min}–{year_max})"
)
save(fig4, "scatter_alcohol_disease")

#  Top 10 alcohol countries in Europe
top_alc = (       # well the Group by country and compute mean alcohol conumption over all year
    df.groupby("country", as_index=False)["alcohol_litres"]
      .mean()
      .sort_values("alcohol_litres", ascending=False)   # it  sort from highest to lowes
      .head(10)      # it keep only top 10
)         # this  Create a bar chart for those top 10 countr
fig5 = px.bar(
    top_alc,
    x="country",
    y="alcohol_litres",# alcjoval in litre 
    title=f"Top 10 European Countries by Average Alcohol Consumption ({year_min}–{year_max})"
)
save(fig5, "bar_top10_alcohol")

# Global uropean mean life expetancy per year
year_stats = (      # this will Group data by year and compute means for lif  and  alcohol and death 
    df.groupby("year", as_index=False)
      .agg(
          mean_life=("life_expectancy_years", "mean"), # lifr mean ecpancy
          mean_alcohol=("alcohol_litres", "mean"),
          mean_disease=("alcohol_disease_rate", "mean"), # mean deseade 
      )
)

fig6 = px.line(
    year_stats,# this is where stats found 
    x="year",
    y="mean_life",
    title=f"Mean Life Expectancy in Europe ({year_min}–{year_max})"
)
save(fig6, "line_mean_life")

#  Mean alcohol per adult per year in Euope
fig7 = px.line(
    year_stats,
    x="year",     # this is  time on x axi
    y="mean_alcohol",     # this is average life expectncy for that yer
    title=f"Mean Alcohol Consumption per Adult in Europe ({year_min}–{year_max})"
)
save(fig7, "line_mean_alcohol")

# Lowest vs highest lifestyle risk coutries
country_risk = (
    df.groupby("country", as_index=False)
      .agg(
          mean_risk=("lifestyle_risk_index", "mean"),      # this average lifestyle ris
          mean_life=("life_expectancy_years", "mean")      # this average life expectany
      )
      .sort_values("mean_risk")     # thisa sort from lowest to highest rik
)

low10 = country_risk.head(10).copy()    # this is one Take 10 lowest-risk countri
low10["group"] = "Lowest 10 risk"

high10 = country_risk.tail(10).copy()    # this Take 10 highest-risk countri
high10["group"] = "Highest 10 risk"

risk_compare = pd.concat([low10, high10], ignore_index=True)    # this is Combine both groups into one DataFrame for plottig

fig8 = px.bar( # it comerses
    risk_compare,
    x="country",
    y="mean_life",
    color="group",
    barmode="group",    # what is does is shoe the grops 
    title=f"Average Life Expectancy in Lowest vs Highest Lifestyle Risk Countries (Europe, {year_min}–{year_max})"
)
save(fig8, "bar_risk_groups_lifeexp")

#  Boxplot of life expecancy by lifestyle risk band
q1 = country_risk["mean_risk"].quantile(0.33)     #  Lowest vs highest lifestyle risk count
q2 = country_risk["mean_risk"].quantile(0.66)   # it show thw country risk 

def risk_band(r):
    if r <= q1:
        return "Low risk"     # this bar height = average life expectan
    elif r <= q2:
        return "Medium risk"    # this colour equall low risk vs high r 
    return "High risk"

country_risk["risk_band"] = country_risk["mean_risk"].apply(risk_band)

df_with_band = df.merge(
    country_risk[["country", "risk_band"]], # now that it can find risk bands 
    on="country",
    how="left"
)

fig9 = px.box(    # what it does is it go back to life experctcy
    df_with_band, # it looks for bands 
    x="risk_band",        # y axis = life expectancy distributi
    y="life_expectancy_years",
    title=f"Life Expectancy Distribution by Lifestyle Risk Band (Europe, {year_min}–{year_max})"
)
save(fig9, "box_risk_band_lifeexp")

#  Mean alcoholc related death rate per year
fig10 = px.line(
    year_stats,
    x="year",        # x-axis equall low/medium high risk bak
    y="mean_disease",
    title=f"Mean Alcohol-attributable Death Rate in Europe ({year_min}–{year_max})"
)
save(fig10, "line_mean_alcohol_disease")      # this  mean alcohol-related death ra
