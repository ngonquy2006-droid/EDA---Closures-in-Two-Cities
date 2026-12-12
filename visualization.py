""""
This module contains functions for visualizing street closure data from
Seattle and San Francisco.
It includes functions to create bar charts for closure counts by month and
by street, and a main function to fetch data through the summarization module
and generate the visualizations.
"""
import matplotlib.pyplot as plt
import pandas as pd
import os

from summarization import data_standardization, fetch_data


def monthly_counts(data: pd.DataFrame) -> pd.Series:
    """
    Count records by start month, including months with zero records.

    Parameters:
    data (pd.DataFrame): The DataFrame containing the street closure data.

    Returns:
    pd.Series: A Series with months as the index and counts as the values.
    """
    counts = data['start date'].dt.month.value_counts()
    return counts.reindex(range(1, 13), fill_value=0)


def street_counts(data: pd.DataFrame) -> pd.Series:
    """
    Return the five most frequent street names and their counts.

    Parameters:
    data (pd.DataFrame): The DataFrame containing the street closure data.

    Returns:
    pd.Series: A Series with street names as the index and counts as
    the values.
    """
    return data['location'].value_counts().head(5)


def plot_months(data: pd.DataFrame, city: str, folder: str) -> None:
    """
    Save a bar chart of sampled closure records by start month.

    Parameters:
    data (pd.DataFrame): The DataFrame containing the street closure data.
    city (str): The name of the city for labeling the chart.
    folder (str): The folder path where the chart image will be saved.
    """
    counts = monthly_counts(data)
    fig, ax = plt.subplots()
    ax.bar(counts.index, counts.values)
    ax.set_xticks(range(1, 13))
    ax.set_xlabel('Start month (1 = January)')
    ax.set_ylabel('Number of sampled records')
    ax.set_title(f'{city}: Closure start months in the 2026 sample')
    fig.tight_layout()

    output_folder = folder
    file_path = os.path.join(output_folder, f'{city}_months.png')
    fig.savefig(file_path)
    plt.close(fig)


def plot_streets(data: pd.DataFrame, city: str, folder: str) -> None:
    """
    Save a bar chart of the most frequent streets in the sample.

    Parameters:
    data (pd.DataFrame): The DataFrame containing the street closure data.
    city (str): The name of the city for labeling the chart.
    folder (str): The folder path where the chart image will be saved.
    """
    counts = street_counts(data)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(counts.index, counts.values)
    ax.invert_yaxis()
    ax.set_xlabel('Number of sampled records')
    ax.set_ylabel('Reported street')
    ax.set_title(f'{city}: Most frequent streets in the 2026 sample')
    fig.tight_layout()

    file_path = os.path.join(folder, f'{city}_streets.png')
    fig.savefig(file_path)
    plt.close(fig)


def plot_duration(data: pd.DataFrame, city: str, folder: str) -> None:
    """
    Save a box plot of permit duration (hours) for one city.

    Parameters:
    data (pd.DataFrame): The DataFrame containing the street closure data.
    city (str): The name of the city for labeling the chart.
    folder (str): The folder path where the chart image will be saved.
    """
    durations = data['duration hours'].dropna()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot(durations)
    ax.set_ylabel('Duration (hours)')
    ax.set_title(f'{city}: Permit duration (2026 sample)')
    fig.tight_layout()
    file_path = os.path.join(folder, f'{city}_duration.png')
    fig.savefig(file_path)
    plt.close(fig)


def plot_duration_comparison(
        seattle_data: pd.DataFrame,
        sf_data: pd.DataFrame, folder: str
        ) -> None:
    """
    Save a box plot comparing permit durations between Seattle
    and San Francisco.

    Parameters:
    seattle_data (pd.DataFrame): The DataFrame containing Seattle
    street closure data.
    sf_data (pd.DataFrame): The DataFrame containing San Francisco
    street closure data.
    folder (str): The folder path where the chart image will be saved.
    """
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot(
        [seattle_data['duration hours'].dropna(),
         sf_data['duration hours'].dropna()],
    )
    ax.set_xticks([1, 2])
    ax.set_xticklabels(['Seattle', 'San Francisco'])

    ax.set_ylabel('Duration (hours)')
    ax.set_title('Permit duration: Seattle vs. San Francisco')

    fig.tight_layout()
    file_path = os.path.join(folder, 'Duration_comparison.png')
    fig.savefig(file_path)
    plt.close(fig)


def main() -> None:
    """Fetch up to 100 records per city with start dates during 2026."""
    dates = ("start_date >= '2026-01-01T00:00:00' AND "
             "start_date < '2027-01-01T00:00:00'")

    seattle = fetch_data('data.seattle.gov', 'ium9-iqtc', 50, dates)
    sf = fetch_data('data.sf.gov', '8x25-yybr', 100, dates)

    seattle = data_standardization(seattle, 'Seattle')
    sf = data_standardization(sf, 'San_Francisco').head(50)

    print(f'Seattle records returned: {len(seattle)}')
    print(f'San Francisco records returned: {len(sf)}')

    if seattle.empty or sf.empty:
        print('Both cities need 2026 records for this comparison.')
        return

    folder = 'visualization images'
    os.makedirs(folder, exist_ok=True)

    plot_months(seattle, 'Seattle', folder)
    plot_streets(seattle, 'Seattle', folder)
    plot_months(sf, 'San Francisco', folder)
    plot_streets(sf, 'San Francisco', folder)
    plot_duration_comparison(seattle, sf, folder)
    print('Saved all five charts.')


if __name__ == '__main__':
    main()
