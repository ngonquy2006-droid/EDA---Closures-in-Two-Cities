# Quy Ngo, Vivian Wang, Najat Alnuaimi
# 11/18/2026
# CSE 163
# Final Project: Street Closures in Two Cities
This project fetches live permit data from the Seattle Open Data Portal and
DataSF via the Socrata API, standardizes the two datasets into a shared schema,
and analyzes how each city defines, distributes, and administers short-term
street closures.

## Requirements
Install these libraries: pandas, matplotlib, sodapy, pytest


## Project Files
summarization.py: Fetches raw data from the Socrata APIs (fetch_data), standardizes both cities to a shared six-column schema (data_standardization), reports dimensions and missingness (data_dimensions), cross-tabulates categorical columns by city (category_comparison), and produces the per-city seven-number summary of permit duration (data_summary). Running this file saves the cleaned datasets to new data/.

visualization.py: Imports the methods from summarization.py to process data and generates all figures used in the report: monthly closure counts per city (plot_months), top-5 street concentrations per city (plot_streets), per-city duration box plots (plot_duration), and a combined Seattle-vs-SF duration box plot (plot_duration_comparison). Figures are saved as PNGs to visualization images/.

summarization_test.py: Unit tests for summarization.py. Verifies schema standardization, cross-tabulation correctness, duration arithmetic, and error handling on unknown columns. Run with pytest.

test_visualization.py: Unit tests for visualization.py. Verifies that plotting functions produce valid PNG files, do not mutate their inputs, and handle empty DataFrames. Run with pytest.

## How to Run
Step 1: Install the required libraries

Step 1.5: If wanted to see the general of the data in a more digestible format than the raw dataset, run summarization.py. Some results are printed, some are saved in the new data/ folder

Step 2: Run visualization.py to generate the visualization

## Notes
Timeout: If the program ever exceed the HTTP timeout. If you see requests.exceptions.ReadTimeout, simply re-run the command — the request usually succeeds on the next attempt. fetch_data passes a longer timeout to the Socrata client to reduce the frequency of this issue.

Variations: Since the program is actively accessing the online data portal, existing data might change every moment, and results can be slightly different than before.