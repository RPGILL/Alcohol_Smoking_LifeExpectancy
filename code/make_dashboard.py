from pathlib import Path      # it Import location from pathlib for eas asnf OSindependent file location stiff
import pandas as pd    # it Import the  pandas for working with tabular data
import plotly.express as px      # it Import Plotly Express for builing interative chart

BASE = Path(__file__).resolve().parents[1]       # it Set up base folders for the project stuff
CLEAN = BASE / "data_clean"        # it  BASE is the project root  and one level above the folder where this file lives
FIGS = BASE / "figures"       # its the  Folder where the cleaned CSV file live   # the Folder where figures and the dashboard HTML will be save
FIGS.mkdir(exist_ok=True)      # it  Create the figures folder if it does not already exist


# it  Load clean dataset and keep only European countries
df = pd.read_csv(CLEAN / "alcohol_smoking_life_2000_latest.csv")       # it Load the cleaned dataset created earlier years from  2000  a nd stuff 

EUROPE_ISO3 = [            # this List of ISO3 country codes beloging to Europe fitered region
    "ALB", "AND", "AUT", "BEL", "BGR", "BIH", "BLR", "CHE", "CYP", "CZE",
    "DEU", "DNK", "ESP", "EST", "FIN", "FRA", "GBR", "GRC", "HRV", "HUN",
    "IRL", "ISL", "ITA", "LIE", "LTU", "LUX", "LVA", "MDA", "MKD", "MLT",
    "MNE", "NLD", "NOR", "POL", "PRT", "ROU", "RUS", "SMR", "SRB", "SVK",
    "SVN", "SWE", "TUR", "UKR", "MCO", "VAT"
]

df = df[df["iso3"].isin(EUROPE_ISO3)].copy()     # it Keep only rows whose ISO3 code is in the European list and copy to avoid warning and things 

year_min = int(df["year"].min())     # this Find minimum and maximum year in the filtered datset for title
year_max = int(df["year"].max())

print(f"Dashboard data: {len(df)} European rows from {year_min}–{year_max}")     # this Print a quick summary of how many rows and what year range i have 


# Aggregations used by multiple chart
year_stats = (
    df.groupby("year", as_index=False)     # the Group by year and compute mean life expectancy and mean alcohol and mean disease rate
      .agg(
          mean_life=("life_expectancy_years", "mean"),
          mean_alcohol=("alcohol_litres", "mean"),
          mean_disease=("alcohol_disease_rate", "mean"),     # it Group by country and compute average risk index and life expectancy for each and stuff 
      )
)

country_risk = (
    df.groupby("country", as_index=False)
      .agg(
          mean_risk=("lifestyle_risk_index", "mean"),
          mean_life=("life_expectancy_years", "mean")
      )
      .sort_values("mean_risk")
)

low10 = country_risk.head(10).copy()       # it Take 10 lowest-risk countrey
low10["group"] = "Lowest 10 risk"

high10 = country_risk.tail(10).copy()      # it  Take 10 highest-risk country
high10["group"] = "Highest 10 risk"

risk_compare = pd.concat([low10, high10], ignore_index=True)     # it Combines low and high risk into a single DataFrame for comparson bar chart

q1 = country_risk["mean_risk"].quantile(0.33)
q2 = country_risk["mean_risk"].quantile(0.66)      # it  Compute 33 percent and 66  quantiles of risk and used to split countries into band


def risk_band(r):     # this is Helper function and it  assign a risk band based on mean_risk val
    if r <= q1:
        return "Low risk"
    elif r <= q2:
        return "Medium risk"
    return "High risk"

       #this  Apply the risk_band function to each country to create a categrical band colum
country_risk["risk_band"] = country_risk["mean_risk"].apply(risk_band)

df_with_band = df.merge(
    country_risk[["country", "risk_band"]],      # it Merges the riskb and back onto the main df so each row knows its country  band
    on="country",
    how="left"
)


# this  Alcohol vs Life Expectancy with country legend and  year slider
   # it  Builds the 10 interactve charts and  narrattive stories
fig1 = px.scatter(
    df,
    x="alcohol_litres",
    y="life_expectancy_years",
    color="country",
    hover_name="country",
    hover_data=["year"],
    animation_frame="year",       # it  Play through years like a movie 
    animation_group="country",     # it  Keep the same country dots linked over time
    title=f"Alcohol vs Life Expectancy in Europe ({year_min}–{year_max})"
)
     # it  Improve legend behaviour and  click to toggle and double bclick to isolate one count
fig1.update_layout(
    legend_title_text="Country",
    legend=dict(
        itemclick="toggle",
        itemdoubleclick="toggleothers"
    )
)
     #it is  Story text that explains what this first chart is tgalking about 
story1 = (
    "From 2000 to 2022, European countries spread between about 5 and 15 litres of "
    "alcohol per adult and life expectancy in the high 60s to low 80s. When we focus on "
    "countries such as Romania, Lithuania or Czechia, they sit in a high-alcohol, "
    "high-life-expectancy corner. At the same time, some lower-drinking countries still "
    "have relatively short lives. This tells us that alcohol alone does not determine "
    "life expectancy in Europe – wealth and strong health systems can partly offset "
    "risky drinking."
)


#  Tobacco vs Life Expectancy and  same interaction style

fig2 = px.scatter(       # its Tobacco and  Life Expectancyand it is same interaction style as fig
    df,
    x="tobacco_prev_pct",
    y="life_expectancy_years",
    color="country",
    hover_name="country",
    hover_data=["year"],
    animation_frame="year",
    animation_group="country",
    title=f"Tobacco vs Life Expectancy in Europe ({year_min}–{year_max})"
)     # Same legend behaiour for fig2

fig2.update_layout(
    legend_title_text="Country",
    legend=dict(
        itemclick="toggle",
        itemdoubleclick="toggleothers"
    )
)

story2 = (
    "Across 2000–2022, smoking prevalence in Europe ranges from under 10% to over 40% "
    "of adults, yet many countries at very different smoking levels achieve life "
    "expectancy above 70 years. Tracking single countries over time shows that declines "
    "in smoking do not always lead to immediate jumps in life expectancy. This suggests "
    "that, in Europe, the impact of smoking on life expectancy is cushioned by other "
    "factors such as healthcare access and broader improvements in living conditions."
)


#  Lifestyle Risk Index vs Life Expectancy and  same controls

fig3 = px.scatter(      #  Lifestyle Risk Index vand  Life Expectancy with combined risk indcator
    df,
    x="lifestyle_risk_index",
    y="life_expectancy_years",
    color="country",
    hover_name="country",
    hover_data=["year"],
    animation_frame="year",
    animation_group="country",
    title=f"Lifestyle Risk Index vs Life Expectancy (Europe, {year_min}–{year_max})"
)      # well it is Same legend behaviour for fig3

fig3.update_layout(
    legend_title_text="Country",
    legend=dict(
        itemclick="toggle",
        itemdoubleclick="toggleothers"
    )
)
     # it is Story text for lifestyle risk index and life expectany
story3 = (
    "When we combine alcohol and smoking into a lifestyle risk index, life expectancy "
    "does fall slightly as risk increases, but the cloud of points still overlaps a lot. "
    "Some high-risk countries reach 75–80 years of life expectancy, while some lower-"
    "risk countries remain below that. This reinforces the idea that lifestyle risks "
    "matter, but they explain only part of the differences in life expectancy between "
    "European countries."
)


#  Alcohol vs Alcohol-related Deaths and  same controls

fig4 = px.scatter(
    df,
    x="alcohol_litres",
    y="alcohol_disease_rate",
    color="country",
    hover_name="country",
    hover_data=["year"],
    animation_frame="year",
    animation_group="country",
    title=f"Alcohol vs Alcohol-related Deaths in Europe ({year_min}–{year_max})"
)     # it is Same legend behaviour for fig4

fig4.update_layout(
    legend_title_text="Country",
    legend=dict(
        itemclick="toggle",
        itemdoubleclick="toggleothers"
    )
)
     # it is Story text for alcohol vs alcohol related deaths
story4 = (
    "Here the link between behaviour and harm is much clearer. Countries that drink "
    "very little sit near the bottom of the chart, while heavier-drinking countries "
    "tend to have higher alcohol-attributable death rates. There is still variation – "
    "some countries manage lower mortality than others at similar alcohol levels – but "
    "overall the data confirms that higher per-capita drinking goes hand-in-hand with "
    "more alcohol-related deaths in Europe."
)


# this is the  Top 10 Alcohol Countries in Europe

top_alc = (
    df.groupby("country", as_index=False)["alcohol_litres"]
      .mean()
      .sort_values("alcohol_litres", ascending=False)
      .head(10)
)
       # it is Bar plot showing which 10 countries drink the most alcohol on averag
fig5 = px.bar(
    top_alc,
    x="country",
    y="alcohol_litres",
    title=f"Top 10 European Countries by Average Alcohol Consumption ({year_min}–{year_max})"
)       # it is Story for top-10 drinking countrie

story5 = (
    "A small group of Eastern and Central European countries consistently drink far "
    "more than the European average across 2000–2022. These top-10 drinkers are the "
    "places where alcohol policy can have the biggest impact. This chart anchors the "
    "dashboard by showing exactly which countries contribute most to Europe’s alcohol "
    "burden."
)


#  Mean Life Expectancy in Europe over Time anbd stuff 

fig6 = px.line(
    year_stats,
    x="year",
    y="mean_life",
    title=f"Mean Life Expectancy in Europe ({year_min}–{year_max})"
)
fig6.update_xaxes(dtick=1)        # it Force a tick label for every year on the x-axs

story6 = (    # it is  Story for trend in life expectancy
    "Despite high levels of alcohol and smoking in many countries, average life "
    "expectancy in Europe rises steadily from the late 60s in 2000 to the mid-75s by "
    "2022, with a sharp dip around 2020–2021 that reflects the COVID-19 pandemic. The "
    "long-term upward trend shows that improvements in healthcare, vaccination and "
    "living standards have outweighed lifestyle risks at the population level."
)


# it is  Mean Alcohol Consumption in Europe over Time

fig7 = px.line(
    year_stats,
    x="year",
    y="mean_alcohol",
    title=f"Mean Alcohol Consumption per Adult in Europe ({year_min}–{year_max})"
)
fig7.update_xaxes(dtick=1)    # it Again show every year as a tic

story7 = (
    "Average alcohol consumption per adult in Europe rises slightly in the early 2000s, "
    "then peaks and gradually declines. The change is modest compared with the big gain "
    "in life expectancy. This suggests that while small reductions in drinking help, "
    "they are only one part of the story – medical progress and wider public-health "
    "measures also play a major role in people living longer."
)


#  Lowest vs Highest Lifestyle Risk Countries

fig8 = px.bar(
    risk_compare,
    x="country",
    y="mean_life",
    color="group",
    barmode="group",
    title=f"Average Life Expectancy in Lowest vs Highest Lifestyle Risk Countries (Europe, {year_min}–{year_max})"
)

story8 = (
    "Comparing the ten lowest-risk and ten highest-risk countries gives a surprising "
    "picture: the high-risk group (in red) often has similar or even higher life "
    "expectancy than the low-risk group (in blue). Many high-risk countries are wealthy "
    "with excellent health systems, while several low-risk countries are poorer. This "
    "underscores the central message of the project: lifestyle risks are important, but "
    "economic and health-system advantages can compensate for them."
)


#  Boxplot  Life Expectancy by Lifestyle Risk Band

fig9 = px.box(
    df_with_band,
    x="risk_band",
    y="life_expectancy_years",
    category_orders={"risk_band": ["Low risk", "Medium risk", "High risk"]},
    title=f"Life Expectancy Distribution by Lifestyle Risk Band (Europe, {year_min}–{year_max})"
)

story9 = (
    "Grouping countries into low, medium and high lifestyle-risk bands shows the trend "
    "we would expect – median life expectancy is lowest in the high-risk band – but the "
    "boxes overlap heavily. Some high-risk countries still reach very high life "
    "expectancy, and some low-risk countries lag behind. This visual confirms that "
    "alcohol and smoking tilt the odds, but they do not fully determine how long people "
    "live in Europe."
)


#  Mean Alcohol-attributable Death Rate over Time

fig10 = px.line(
    year_stats,
    x="year",
    y="mean_disease",
    title=f"Mean Alcohol-attributable Death Rate in Europe ({year_min}–{year_max})"
)
fig10.update_xaxes(dtick=1)

story10 = (
    "The average alcohol-attributable death rate in Europe moves up and down between "
    "2000 and 2022 and does not fall as sharply as life expectancy rises. This means "
    "that even though Europeans are living longer overall, alcohol remains a persistent "
    "public-health burden. Health systems are saving more lives, but they continue to "
    "carry the cost of alcohol-related disease and injury."
)


# it Build narrative scrolling dashboard text  chart sections

sections = [
    {
        "fig": fig1,
        "title": "How do alcohol levels relate to life expectancy in Europe?",
        "subtitle": "IN THIS SECTION YOU CAN: use the legend and year slider to compare drinking and life expectancy for specific countries.",
        "story": story1,
        "image": "photo_alcohol_life.png",
        "image_alt": "Illustration of alcohol and life expectancy"
    },
    {
        "fig": fig2,
        "title": "Does smoking explain life expectancy differences?",
        "subtitle": "IN THIS SECTION YOU CAN: see how average life expectancy varies across countries with different smoking prevalence.",
        "story": story2,
        "image": "photo_tobacco_life.png",
        "image_alt": "Illustration of smoking and health"
    },
    {
        "fig": fig3,
        "title": "What happens when we combine alcohol and smoking?",
        "subtitle": "IN THIS SECTION YOU CAN: explore a combined lifestyle risk index and its relationship with life expectancy.",
        "story": story3,
        "image": "photo_risk_index.png",
        "image_alt": "Lifestyle risk index graphic"
    },
    {
        "fig": fig4,
        "title": "How strongly does alcohol drive alcohol-related deaths?",
        "subtitle": "IN THIS SECTION YOU CAN: compare drinking levels with the rate of alcohol-attributable deaths in each country.",
        "story": story4,
        "image": "photo_alcohol_deaths.png",
        "image_alt": "Alcohol-related deaths graphic"
    },
    {
        "fig": fig5,
        "title": "Where is alcohol use highest in Europe?",
        "subtitle": "IN THIS SECTION YOU CAN: identify the ten European countries that drink the most on average.",
        "story": story5,
        "image": "photo_top_drinkers.png",
        "image_alt": "Top drinking countries illustration"
    },
    {
        "fig": fig6,
        "title": "How has life expectancy changed over time?",
        "subtitle": "IN THIS SECTION YOU CAN: follow the average European life expectancy for every year from "
                    f"{year_min} to {year_max}.",
        "story": story6,
        "image": "photo_life_trend.png",
        "image_alt": "Life expectancy trend illustration"
    },
    {
        "fig": fig7,
        "title": "How have alcohol levels changed over time?",
        "subtitle": "IN THIS SECTION YOU CAN: compare the trend in average alcohol consumption with the life expectancy trend.",
        "story": story7,
        "image": "photo_alcohol_trend.png",
        "image_alt": "Alcohol consumption trend illustration"
    },
    {
        "fig": fig8,
        "title": "Do high-risk countries always have shorter lives?",
        "subtitle": "IN THIS SECTION YOU CAN: contrast average life expectancy in the ten lowest- and highest-risk countries.",
        "story": story8,
        "image": "photo_risk_groups.png",
        "image_alt": "Comparison of low and high risk groups"
    },
    {
        "fig": fig9,
        "title": "How different are life expectancy distributions across risk bands?",
        "subtitle": "IN THIS SECTION YOU CAN: see the spread of life expectancy within low, medium and high lifestyle risk bands.",
        "story": story9,
        "image": "photo_risk_bands.png",
        "image_alt": "Boxplot-style distribution icon"
    },
    {
        "fig": fig10,
        "title": "Is alcohol-related harm declining as life expectancy rises?",
        "subtitle": "IN THIS SECTION YOU CAN: follow the average alcohol-attributable death rate over time.",
        "story": story10,
        "image": "photo_death_trend.png",
        "image_alt": "Alcohol death rate trend illustration"
    },
]

html_start = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Alcohol, Smoking & Life Expectancy in Europe – Dashboard</title>
  <style>
    body {{
      font-family: Arial, sans-serif;
      margin: 0;
      padding: 0;
      background: #f5f5f7;
    }}
    .page {{
      max-width: 1200px;
      margin: 0 auto 40px auto;
      background: #ffffff;
      border-radius: 18px;
      box-shadow: 0 6px 18px rgba(0,0,0,0.15);
      padding: 30px 40px 40px 40px;
    }}
    h1 {{
      text-align: left;
      margin: 0 0 6px 0;
      font-size: 30px;
      color: #222;
    }}
    .hero {{
      display: flex;
      align-items: center;
      gap: 24px;
      margin-bottom: 18px;
      justify-content: space-between;
    }}
    /* existing hero-map class (kept, but not used now) */
    .hero-map {{
      width: 380px;
      max-width: 100%;
      height: auto;
      border-radius: 14px;
      box-shadow: 0 3px 10px rgba(0,0,0,0.25);
    }}
    /* NEW: simple CSS carousel */
    .hero-carousel {{
      position: relative;
      width: 380px;
      max-width: 100%;
      height: 260px;
      border-radius: 14px;
      overflow: hidden;
      box-shadow: 0 3px 10px rgba(0,0,0,0.25);
    }}
    .hero-slide {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
      opacity: 0;
      animation: heroFade 15s infinite;
    }}
    .hero-slide:nth-child(1) {{
      animation-delay: 0s;
    }}
    .hero-slide:nth-child(2) {{
      animation-delay: 5s;
    }}
    .hero-slide:nth-child(3) {{
      animation-delay: 10s;
    }}
    @keyframes heroFade {{
      0%   {{ opacity: 0; }}
      8%   {{ opacity: 1; }}
      25%  {{ opacity: 1; }}
      33%  {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    .intro-text {{
      font-size: 14px;
      color: #555;
      max-width: 900px;
      margin-bottom: 20px;
      line-height: 1.6;
    }}
    .section {{
      display: flex;
      flex-direction: row;
      gap: 26px;
      margin-top: 35px;
      align-items: flex-start;
    }}
    .section:nth-child(even) {{
      flex-direction: row-reverse;
    }}
    .section-text {{
      flex: 0 0 40%;
      font-size: 13px;
      color: #444;
      line-height: 1.6;
    }}
    .section-text h2 {{
      font-size: 18px;
      margin: 0 0 4px 0;
      color: #0b4f9c;
    }}
    .section-subtitle {{
      font-size: 11px;
      letter-spacing: 0.6px;
      text-transform: uppercase;
      color: #0b4f9c;
      margin: 0 0 8px 0;
      font-weight: bold;
    }}
    .section-chart {{
      flex: 0 0 60%;
    }}
    .section-story {{
      margin-top: 6px;
    }}
    .section-photo {{
      width: 260px;
      height: 180px;
      object-fit: cover;
      border-radius: 12px;
      margin-bottom: 10px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.25);
      display: block;
    }}
    @media (max-width: 900px) {{
      .section {{
        flex-direction: column;
      }}
      .section:nth-child(even) {{
        flex-direction: column;
      }}
      .section-text, .section-chart {{
        flex: 1 1 auto;
      }}
      .hero {{
        flex-direction: column;
        align-items: flex-start;
      }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <div class="hero">
      <div>
        <h1>Alcohol, Smoking & Life Expectancy in Europe ({year_min}–{year_max})</h1>
      </div>
      <div class="hero-carousel">
        <!-- make sure these three files exist in figures/img/ -->
        <img class="hero-slide" src="img/europe_map.png" alt="Map of Europe" />
        <img class="hero-slide" src="img/smoking.png" alt="Smoking illustration" />
        <img class="hero-slide" src="img/alcohal.png" alt="Alcohol illustration" />
      </div>
    </div>
    <div class="intro-text">
      <p>
        This dashboard explores how alcohol consumption and smoking relate to life expectancy and
        alcohol-attributable deaths across European countries from {year_min} to {year_max}.
        Each section combines an interactive chart on the right with an explanation and small visual cue on the left.
      </p>
      <p>
        Overall, we find that alcohol clearly drives alcohol-related deaths, but lifestyle risks on their own
        only partly explain differences in life expectancy. Economic development and strong health systems
        allow some high-risk countries to maintain long lives, while lower-risk but poorer countries lag behind.
      </p>
    </div>
"""

html_end = """
  </div>
</body>
</html>
"""      # it Start building the full HTML by putting the header and ntro firs

parts = [html_start]
      #  Add each section image and  text and  chart into the HTML
for i, sec in enumerate(sections):          # it Only include plotly.js once or the first chart to keep file small
    fig = sec["fig"]
    title = sec["title"]
    subtitle = sec["subtitle"]
    story = sec["story"]
    image = sec.get("image")
    image_alt = sec.get("image_alt", "")
    include_js = "cdn" if i == 0 else False
    fig.update_layout(margin=dict(t=60, l=50, r=10, b=50))      # it  Tighten margins around the chart for nicer layo
    inner_html = fig.to_html(full_html=False, include_plotlyjs=include_js)       # it Convert the Plotly figure to a chunk of HTML and div and  scrip

    photo_html = ""       # If an image filename is providedand it  build the HTML tag for 
    if image:
        photo_html = f'<img class="section-photo" src="img/{image}" alt="{image_alt}"/>'
       # it Append a complete section block left text and  right chart to the HTML parts list
    parts.append(
        '<div class="section">'
        '<div class="section-text">'
        f'{photo_html}'
        f'<h2>{title}</h2>'
        f'<p class="section-subtitle">{subtitle}</p>'
        f'<div class="section-story">{story}</div>'
        '</div>'
        f'<div class="section-chart">{inner_html}</div>'
        '</div>'
    )

parts.append(html_end)        # what happens After all sections, append the closing HT

dashboard_html = "".join(parts)     # it Join all the HTML pieces into one long string

out_path = FIGS / "dashboard.html"
with open(out_path, "w", encoding="utf-8") as f:     # wheb Path where the final dashboard HTML will be sav
    f.write(dashboard_html)        # when Write the HTML string to disk using UTF8 encodin

print(f"\nSaved narrative dashboard to: {out_path}")           # when it Confirm in the console where the dashboard has been savw
