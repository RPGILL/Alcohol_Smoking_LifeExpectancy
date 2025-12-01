from pathlib import Path      # this is  pathlib gives us easy and  cross-platform  handling Windows Mac Lin and stuff
import xml.etree.ElementTree as ET     # this is xml etree ElementTree is the standard Python library for parsing XML file and stuff
import pandas as pd       # this is  pandas will hold the parsed XML data in a Datarame and save it as CSv
# this is Set up base folders and XML path and stuff 
BASE = Path(__file__).resolve().parents[1]       # this is BASE is the project root folder so the one level above the folder where this script lives
RAW = BASE / "data_raw"     # gthis is RAW points to the folder that stores the origial raw data file

xml_path = RAW / "unsd_per_capita_gdp.xml"     # this is Full path to the UNSD XML file that we downloade

# Parse XML tree into eleement
tree = ET.parse(xml_path)     # it Read the XML file into an ElementTree object and stuff 
root = tree.getroot()    # this Get the root element of the XML tree  top level tag

rows = []      # this  Get the text content inide the field tag actual cell value

# Each record is one row
for rec in root.findall(".//record"):
    row = {}
    # for  Each field name value field becoms one column
    for field in rec.findall("field"):
        name = field.attrib.get("name")
        text = field.text
        row[name] = text
    rows.append(row)     # well After procesing all field in this record add the row to the rows l
    # it  Convert list of rows into a panda
df = pd.DataFrame(rows)      # it Creates a DataFrae where each row is one GDP recod

print("Parsed rows:", len(df))        # it Print basic info to check that parsing work
print("Columns:", df.columns)     # How many rows we extracte
print(df.head())     # well it tells Which columns were creat

# it Saves  to CSV next to other raw files
csv_path = RAW / "unsd_per_capita_gdp.csv"        # it  Define output CSV path in the same raw data fold
df.to_csv(csv_path, index=False)    # it Saves the DataFrame as a CSV file without the pandas index column
print(f"\nSaved CSV to: {csv_path}")      # it  Confirm where the CSV was saved
