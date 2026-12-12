import streamlit as st
st.title("BMI Calculator")
#Create the title first
height_unit=st.radio("Height unit", ("Meters","Feet"))
#let the user chooese the height unit first with checkboxes
height=st.number_input(f"Height ({height_unit.lower()})", min_value=0.0, step=0.01)
#height_unit.lower() just simply convert the result the user choose (either Meters or Feet) to all lowercases
#step=0.01 means how much the value change when the user click + or -
#height let the user enter their weight
weight_unit=st.radio("Weight unit", ("Kilograms","Pounds(lbs)"))
weight=st.number_input(f"Weight ({weight_unit.lower()})", min_value=0.0, step=0.1)
#weight_unit let the user chooese the unit for the weight 
#weight let the user enter their weight 
#create a button for the user to click on to start the BMI calculation
if st.button("Calculate BMI"):
    if height>0 and weight>0:
        #we convert all units to meters or kilograms onll for BMI calculation
        if height_unit=="Feet":
            height=height*0.3048
        if weight_unit=="Pounds(lbs)":
            weight=weight*0.45359237
        bmi=weight / height**2
        #standard formula for BMI
        st.write(f"Your BMI is **{bmi:.2f} kg/m²**.")
        #shows the user the BMI result with its value up to 2 decimal points
    else:
        st.write("Enter a height and weight greater than zero")
