
import streamlit as st
import pandas as pd

st.title("Student Performance Analyzer")

name = st.text_input("Enter Student Name")

m1 = st.number_input("Python Marks", 0, 100)
m2 = st.number_input("Maths Marks", 0, 100)
m3 = st.number_input("Physics Marks", 0, 100)

if st.button("Analyze"):
    total = m1 + m2 + m3
    avg = total / 3

    st.subheader("Student Report")
    st.write("Name:", name)
    st.write("Total:", total)
    st.write("Average:", avg)

    if avg >= 90:
        grade = "A"
    elif avg >= 75:
        grade = "B"
    elif avg >= 50:
        grade = "C"
    else:
        grade = "Fail"

    st.success("Grade: " + grade)

    chart = pd.DataFrame({
        "Subject": ["Python", "Maths", "Physics"],
        "Marks": [m1, m2, m3]
    })

    st.bar_chart(chart.set_index("Subject"))
