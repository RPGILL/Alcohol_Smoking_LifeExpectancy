from pathlib import Path     # it is Pathlib for easy and OSindpendent file locatin
import pandas as pd      #  its Pandas for reading CSV and  XML files as DataFrame and stuff

BASE = Path(__file__).resolve().parents[1]      # its a  Project root flder one level up from this scrpt
RAW = BASE / "data_raw"      # its Folder where al the  raw data files are store

files = [      # its a  List of raw data filname to inspect
    "who_alcohol_per_capita.csv",
    "who_tobacco_prevalence.csv",
    "ihme_gbd_alcohol_disease.csv",
    "Life Expectancy.csv",
     "unsd_per_capita_gdp.csv",
]     # the  Loop through each file name in the lst

for fname in files:      # it Builds the  full path stuff to the file inside data_raw
    path = RAW / fname    
    print("=" * 80)     # it Print a separator line for readabily
    print(f"FILE: {path}")      # it Show which file are about to inspet
    if fname.endswith(".csv"):      # it Load the file into a DatFrame anfd depending on its extenstn
        df = pd.read_csv(path)      # If it a CSV file
    elif fname.endswith(".xml"):      #   it read it with read csv
        df = pd.read_xml(path)      # If it  an XML file
    else:                 # Fallback for any other extensin
        df = pd.read_csv(path)  # fallback
 
    print("COLUMNS:", list(df.columns))                # ot Print the list of column names in this fil
    print(df.head(5))     # it Show the first 5 rows so we see the structur
    print()     # it  Blank line for spcing between file
