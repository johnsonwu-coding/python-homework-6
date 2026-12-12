from io import StringIO
import bs4
import pandas as pd
import plotly.express as px
import requests as rq
import streamlit as st
#streamlit reruns the script when a widget changes. Reuse the download data
@st.cache_data(ttl=3600)
#this line tells streamlit it can reuse the function's result (result of the function load_gdp_tables) for up to 3600 seconds (or a hour)
#when you click UN after looking at IMF, the app can reuse the same scraped table because it already containes all 3 sources
#all the lines below is the same as homework 5, to generate the 2 tables needed for merge, the wikitable and the continent 
def load_gdp_tables():
    #instruction 1 the GDP table 
    gdp_url="https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)"
    page=rq.get(gdp_url, headers={"User-Agent": "JHU-Streamlit-GDP/1.0 (educational GDP table scraping)"}, timeout=30)
    #download the webpage,  2nd line creates a python dictionary containing one HTTP header 
    #User-Agent is the header nam, and the string on the right identifies your script to Wikipedia, have to ask chatGPT for help
    bs4page=bs4.BeautifulSoup(page.text, "html.parser")
    #parse the entire html response so you can search it by tages and attributes
    table=bs4page.find("table", {"class":"wikitable"})
    #Find the first <table> with the CSS class wikitable
    gdp_table=pd.read_html(StringIO(str(table)))[0]
    #Converts the table's HTML into a pandas dataframe
    #The GDP table does not give each country a region(continent)
    #The continent look up csv on github with a link seen later help us give each country a region 
    regions_url = "https://raw.githubusercontent.com/zelima/country-continents/master/data/country-continents.csv"
    regions = pd.read_csv(regions_url, keep_default_na=False)
    #keep_default_na=False preserves the lookup code NA, which stands for North America
    regions["Country"] = regions["Country"].replace({
        "Democratic Republic of the Congo": "DR Congo",
        "Republic of the Congo": "Congo",
        "Macao": "Macau",
        "Macedonia": "North Macedonia",
        "Swaziland": "Eswatini",
        "East Timor": "Timor-Leste",
        "Sao Tome and Principe": "São Tomé and Príncipe",
        "Micronesia": "Federated States of Micronesia",
        "Palestinian Territory": "Palestine",
        "Curacao": "Curaçao",
    })
    #match the spelling of country names in the continent lookup table and gdp table
    regions.loc[regions["Country"] == "Timor-Leste", "Continent"] = "AS"
    # The UN and World Bank columns also report these areas separately.
    regions.loc[len(regions)] = ["Zanzibar", "AF"]
    regions.loc[len(regions)] = ["Channel Islands", "EU"]
    regions["Region"] = regions["Continent"].replace({
        "AF": "Africa",
        "AS": "Asia",
        "EU": "Europe",
        "NA": "North America",
        "OC": "Oceania",
        "SA": "South America",
        "AN": "Antarctica",
    })
    return gdp_table, regions

st.title("Nominal GDP by Region")
source=st.radio("GDP source",("IMF","UN","World Bank"))
#let the user choose the GDP source by checkboxes
gdp_table, regions = load_gdp_tables()
country_column, imf_column, world_bank_column, un_column = gdp_table.columns[:4]
#take the first 4 column names in their WikiTable orders
source_columns = {"IMF": imf_column, "UN": un_column, "World Bank": world_bank_column}
#The source_columns dictionary connects each radiolabel to its actual column name
#for example, if you click UN, source_column[source] gets the column headed United Nations, even though the button itself says UN
selected_column = source_columns[source]

# Apply the Homework 5 cleaning steps to the selected source column.
gdp = gdp_table[[country_column, selected_column]].rename(
    columns={country_column: "Country", selected_column: "Source entry"}
)
gdp["Country"] = gdp["Country"].str.replace(r"\[[^\]]*\]", "", regex=True).str.strip()
#remove the foodnote bracket in the wikitable like [n 1]
amount = gdp["Source entry"].astype(str).str.extract(r"^\s*([0-9,]+)")[0]
gdp["GDP"] = pd.to_numeric(amount.str.replace(",", "", regex=False))
#turn the GDP values into number instead of strings
gdp = gdp.loc[(gdp["Country"] != "World") & gdp["GDP"].notna()]

gdp = pd.merge(gdp, regions[["Country", "Region"]], on="Country", how="left")
#left join the gdp table to the region table
unmatched = gdp.loc[gdp["Region"].isna(), "Country"]
if len(unmatched) > 0:
    st.write(f"Region lookup needed for: {', '.join(unmatched)}.")
    gdp["Region"] = gdp["Region"].fillna("Unclassified")
    #check if there is any unmatched results of a country's region

#display the figrue based on the user choice of GDP source
gdp_fig = px.bar(
    gdp,
    x="Region",
    y="GDP",
    color="Country",
    barmode="stack",
    hover_data=["Source entry"],
    labels={"GDP": "Nominal GDP (millions of US dollars)"},
    title=f"Nominal GDP by region | {selected_column.split('[')[0].strip()}",
)
gdp_fig.update_layout(showlegend=False)
st.plotly_chart(gdp_fig)