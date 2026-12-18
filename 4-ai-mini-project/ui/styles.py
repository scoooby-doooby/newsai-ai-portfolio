import streamlit as st


def apply_styles():
    st.markdown("""<style>
    .block-container {max-width: 1160px; padding-top: 2.2rem; padding-bottom: 3rem;}
    h1 {letter-spacing: -0.04em; font-weight: 760;}
    h2,h3 {letter-spacing: -0.025em;}
    [data-testid="stMetric"] {background: #eef5f3; border: 1px solid #d9e9e4; border-radius: 14px; padding: 16px;}
    [data-testid="stMetricValue"] {color: #126d64;}
    [data-testid="stSidebar"] {border-right: 1px solid #dce8e5;}
    </style>""", unsafe_allow_html=True)
