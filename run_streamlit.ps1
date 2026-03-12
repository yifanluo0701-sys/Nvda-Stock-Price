Set-Location -Path $PSScriptRoot

py -m pip install -r requirements.txt
py -m streamlit run nvda_tracker.py

