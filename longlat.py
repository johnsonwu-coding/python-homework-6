import pandas as pd
import streamlit as st
#create a title for the longtitude and latitude map
st.title("Longtitude and Latitude Map")
longtitude=st.number_input(
    "Longtitude", min_value=-180.0, max_value=180.0,
    value=-76.5913, step=0.0001, format="%.4f"
)
#create a number input box for user to enter the longtitude
#value=-76.5913 is the default value for the number input box 
#step=0.0001 means how much the value change when the user click + or -
latitude=st.number_input(
    "Latitude", min_value=-90.0, max_value=90.0,
    value=39.2973, step=0.0001, format="%.4f"
)
#create a number input box for the user to enter latitude, default value is 39.2973
#One row gives the map one marker at the entered coordinates
location=pd.DataFrame({"lat":[latitude], "lon":[longtitude]})
st.map(location, zoom=11)