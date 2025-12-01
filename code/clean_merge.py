from pathlib import Path     # it is  Pathlib gives good help stuff for working with file paths
import pandas as pd    # this is Pandas which is used for loading and manipulating tabular data

BASE = Path(__file__).resolve().parents[1]    # what is does is it Find the project root and one folder above this scrip
RAW = BASE / "data_raw"      # well it is a Folder where the original raw CSV files are stored
CLEAN = BASE / "data_clean"    # this is Folder where the cleaned and combined CSV is  saved

MIN_YEAR = 2000  # what it does is it keep all years >= 2000 and it will only keep data from year 2000 onward


# it  LOAD RAW FILES and stuff
who_alc = pd.read_csv(RAW / "who_alcohol_per_capita.csv")    # it Load WHO alcohol-per-capita data
who_tob = pd.read_csv(RAW / "who_tobacco_prevalence.csv")      # it Load WHO tobacco-prevalence dat
ihme    = pd.read_csv(RAW / "ihme_gbd_alcohol_disease.csv")     # this  Load IHME alcohol-related disease data
life    = pd.read_csv(RAW / "Life Expectancy.csv")   # this Load life expectancy data
gdp     = pd.read_csv(RAW / "unsd_per_capita_gdp.csv")    # it Load GDP data from UNS

print("WHO alcohol:", who_alc.shape)   # it  Print number of rows anfvcolumns of alcohol datase
print("WHO tobacco:", who_tob.shape)   # this Print shape of tobacco dataset
print("IHME GBD:", ihme.shape)    # thsi Print shape of IHME dataset
print("Life expectancy:", life.shape)   # it Print shape of life expectancy dataset
print("UNSD GDP:", gdp.shape)    # it Print shape of GDP dataset


# it KEEP and RENAME COLUMNS TO STANDARD NAMES

# WHO alcohol per capta litres of pure alcohol 15+
who_alc = who_alc.rename(columns={     # it Rename selected WHO alcohol columns
    "Location": "country",     #   Location country name and stuff
    "SpatialDimValueCode": "iso3",  #  it  ISO3 code column
    "Period": "year",   #  it is  Period calendar yea
    "FactValueNumeric": "alcohol_litres"   #  this  Numeric value litres of alcohol per aduld
})[["country", "iso3", "year", "alcohol_litres"]]    #well it  Keep only these four columns in this orde

# this is WHO tobacco prevalence
# the Multiple rows per country and year Male, Female, Both sexes take mean per country-year
who_tob_grouped = (      # it Create grouped table for tobacco data
    who_tob       # it does Take mean percentage for each country-yea
    .groupby(["GEO_NAME_SHORT", "DIM_TIME"], as_index=False)["PERCENT_POP_N"]  # it Standrdise column names for tobacco data
    .mean()
)

who_tob = who_tob_grouped.rename(columns={
    "GEO_NAME_SHORT": "country",  #  its  Country name
    "DIM_TIME": "year",     #   its Year
    "PERCENT_POP_N": "tobacco_prev_pct"     #  it is Tobacco prevalence (% of population
})[["country", "year", "tobacco_prev_pct"]]     # it Keep relevant columns onl

# this is  IHME GBD alcohol-related deaths and  rate
ihme = ihme.rename(columns={     # it Rename life ihme dataset column and stuff
    "location_name": "country",     #  its  Country name
    "year": "year",     #   its Year
    "val": "alcohol_disease_rate"
})[["country", "year", "alcohol_disease_rate"]]         #   its a Long column name to shorter standard nam

# Life expectancy at birth and  both sexes
life = life.rename(columns={      #  its Rename life expectancy dataset column
    "Entity": "country",    #  thid is Country name
    "Code": "iso3",  # its   ISO3 code
    "Year": "year",     #   its Year
    "Period life expectancy at birth - Sex: total - Age: 0": "life_expectancy_years"
})[["country", "iso3", "year", "life_expectancy_years"]]     # it Keep selected columns

# UNSD GDP total GDP
gdp = gdp.rename(columns={    #it Rename GDP dataset column
    "Country or Area": "country",  #  thid is Country name
    "Year": "year",   # its   ISO3 code
    "Value": "gdp_value"     #  its  GDP value (currency units
})[["country", "year", "gdp_value"]]        #it  Keep only these three colum


# it make sure YEAR IS NUMERIC
for df in (who_alc, who_tob, ihme, life, gdp):      # well its Loop over each datframe is loaded
    df["year"] = pd.to_numeric(df["year"], errors="coerce")      # what it does is Convert the year column to numeric invalid values become NaN coerce


# FILTER TO YEARS from 2000
who_alc_y = who_alc[who_alc["year"] >= MIN_YEAR]     # well it  Keep only rows from 2000+ in alcohol dat
who_tob_y = who_tob[who_tob["year"] >= MIN_YEAR]     # it isd Same filtering for tobacco dat
ihme_y    = ihme[ihme["year"] >= MIN_YEAR]    # it is Same for IHME disease data
life_y    = life[life["year"] >= MIN_YEAR]   #its  Same for life expectancy data
gdp_y     = gdp[gdp["year"] >= MIN_YEAR]           # its Same for GDP data

print(f"\nRows for years >= {MIN_YEAR}:")      # it Print header for filtered shape and stuff
print("WHO alcohol:", who_alc_y.shape)    # it Print shape after year filter alcohl
print("WHO tobacco:", who_tob_y.shape)   # it Print shape after year filter tobacco
print("IHME GBD:", ihme_y.shape)       # it Print shape after year filter IHME
print("Life expectancy:", life_y.shape)    #it  Print shape after year filter life expectan
print("UNSD GDP:", gdp_y.shape)        # it Print shape after year filter GDP


# MERGE DATASETS FROM DIFFERENT SOURCES anf things
# well Start from life expectancy which has country and iso3
df = life_y       # it Use life expectncy dataframe as the base table

df = df.merge(
    who_alc_y[["country", "year", "alcohol_litres"]],
    on=["country", "year"],
    how="inner"
)         #it Merge WHO alcohol data into base table and  keeping only rows that exist in both iner join

df = df.merge(
    who_tob_y,
    on=["country", "year"],
    how="inner"
)          # it Merge tobacco data and again it keep only rows with both life plus  tobacco data

df = df.merge(
    ihme_y,
    on=["country", "year"],
    how="left"
)        # it Merge IHME disease data anf left join so that it  keep all rows even if IHME is missig

df = df.merge(
    gdp_y,
    on=["country", "year"],
    how="left"
)         # it Merge GDP data using a left join anf missing GDP will be NaN but row is kept

print("\nAfter merge:", df.shape)        # it Print shape of the cobined table



# MISSING DATA HANDLING 
print("\nMissing values per column BEFORE drop:")       # well it  Count missing values per column before cleang
print(df.isna().sum())

# Drop rows missing any key variables stuff
df_clean = df.dropna(subset=["alcohol_litres", "tobacco_prev_pct", "life_expectancy_years"])      # it Remove any row that does not have alcohol tobacco or life expectancy valu

print("\nAfter dropping rows with missing key fields:", df_clean.shape)       # it Show how many rows remain after dropping incomplete recor


# CREATE NEW FEATURE S
# it Normalise alcohol and tobacco to 0 1 and create combined lifestyle risk indx

for col in ["alcohol_litres", "tobacco_prev_pct"]:      # for the Loop through the two behaviour column
    col_min = df_clean[col].min()     # it Find the minimum value in that colum
    col_max = df_clean[col].max()     # it Find maximum value in that colum
    if pd.isna(col_min) or pd.isna(col_max) or col_max == col_min:
        df_clean[col + "_norm"] = 0.0      # If invalid or constant it set normalised column to o
    else:
        df_clean[col + "_norm"] = (df_clean[col] - col_min) / (col_max - col_min)      # Standard min-max normalisation: value mapped into range 0-1

df_clean["lifestyle_risk_index"] = (          # it Create a new combined risk indicatr
    df_clean["alcohol_litres_norm"] + df_clean["tobacco_prev_pct_norm"]       #   it Normalised alcohol scor and Normalised tobacco score
)
        # its Higher lifestyle_risk_index means higher combined risk from alcohol and smokig
print("\nClean dataset preview:")         # it Show first few rows of the final clean tablw
print(df_clean.head())


#  SAVE CLEAN DATASET 
CLEAN.mkdir(exist_ok=True)       # it Make sure the clean-data folder exist
out_path = CLEAN / f"alcohol_smoking_life_{MIN_YEAR}_latest.csv"         #it Build the output file path and including the starting year in the file na
df_clean.to_csv(out_path, index=False)       # it Save the cleaned dataframe to CSV o row index
print(f"\nSaved cleaned data to: {out_path}")    # it Confirm where the file was writtn
