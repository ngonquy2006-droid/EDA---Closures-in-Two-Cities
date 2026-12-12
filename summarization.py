"""
This module contains functions for fetching, standardizing,
and summarizing street closure data from Seattle and San Francisco.
It includes functions to fetch data from Socrata APIs, standardize the
datasets, check for missing data, compare categories between the two
cities, and summarize the data with basic statistics.
"""

import pandas as pd
from sodapy import Socrata
import os

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)


def fetch_data(
    domain: str,
    dataset_id: str,
    limit: int,
    date: str
) -> pd.DataFrame:
    """
    Fetch data from a Socrata API and return it as a pandas DataFrame.

    Parameters:
    domain (str): The domain of the Socrata API.
    dataset_id (str): The dataset identifier.
    limit (int): The maximum number of records to fetch.
    date (str): The date filter for the query.

    Returns:
    pd.DataFrame: A DataFrame containing the fetched data.
    """
    client = Socrata(domain, None, timeout=60)
    results = client.get(dataset_id, limit=limit, where=date)

    df = pd.DataFrame.from_records(results)

    return df


def data_standardization(df: pd.DataFrame, city_name: str) -> pd.DataFrame:
    """
    Standardize the Seattle dataset by renaming columns and
    converting date into datetime format.

    Parameters:
    df (pd.DataFrame): The original Seattle dataset.
    city_name (str): The name of the city.

    Returns:
    pd.DataFrame: The standardized Seattle dataset.
    """
    # Rename columns for consistency
    standard_df = df.copy()
    # standard_columns = [
    #     'type',
    #     'start date',
    #     'end date',
    #     'location',
    #     'from intersection',
    #     'to intersection'
    # ]

    if city_name == 'Seattle':
        standard_df = standard_df[['permit_type', 'start_date', 'end_date',
                                   'street_on', 'street_from', 'street_to']]
        standard_df = standard_df.rename(columns={
            'permit_type': 'type',
            'start_date':  'start date',
            'end_date':    'end date',
            'street_on': 'location',
            'street_from': 'from intersection',
            'street_to': 'to intersection',
        })

    elif city_name == 'San_Francisco':
        if 'status' in standard_df.columns:
            status_mask = standard_df['status'] == 'Permitted'
            standard_df = standard_df[status_mask]

        standard_df = standard_df[['type', 'start_date', 'end_date',
                                   'street', 'from_st', 'to_st']]
        standard_df = standard_df.rename(columns={
            'type': 'type',
            'start_date':  'start date',
            'end_date':    'end date',
            'street': 'location',
            'from_st': 'from intersection',
            'to_st': 'to intersection',
        })

    standard_df['start date'] = pd.to_datetime(standard_df['start date'])
    standard_df['end date'] = pd.to_datetime(standard_df['end date'])
    valid = standard_df['start date'].dt.year.between(2000, 2100)
    standard_df = standard_df[valid]

    standard_df['duration hours'] = (
        standard_df['end date'] - standard_df['start date']
        ).dt.total_seconds() / 3600

    return standard_df


def data_dimensions(df: pd.DataFrame, name: str) -> None:
    """
    Print the dimensions of the DataFrame and check for missing data.

    Parameters:
    df (pd.DataFrame): The DataFrame to inspect.
    name (str): The name of the dataset for display purposes.
    """
    # Basic EDA inspection fulfilling project requirements
    print(f'{name} Dataset Dimensions: {df.shape[0]} rows, '
          f'{df.shape[1]} columns')

    # Check for missing data
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / len(df)) * 100
    missing_pct = missing_pct[missing_pct > 0]

    if missing_pct.empty:
        print(f'{name} has no missing data.')
    else:
        print(f'{name} Missing Data Percentage:')
        print(missing_pct)

    if 'city' in df.columns:
        per_city = df.isnull().groupby(df['city']).mean().mul(100)
        per_city = per_city.loc[:, (per_city > 0).any(axis=0)]
        if not per_city.empty:
            print(f'{name} Missing Data Percentage by city:')
            print(per_city)


def category_comparison(df: pd.DataFrame, category: str) -> pd.DataFrame:
    """
    Compare a category between Seattle and San Francisco datasets.

    Parameters:
    df (pd.DataFrame):
    The combined DataFrame containing both datasets.
    category (str): The category to compare.

    Returns:
    pd.DataFrame: A DataFrame showing the comparison of the specified category.
    """
    if category not in df.columns:
        raise KeyError(f"'{category}' is not a column of the DataFrame")

    comparison_df = (df.groupby('city')[category]
                     .value_counts().unstack(level=0)
                     .fillna(0).astype(int))

    return comparison_df


def data_summary(
    df: pd.DataFrame,
    numeric1: str,
    numeric2: str
) -> pd.DataFrame:
    """
    Print a summary of the DataFrame, including data types and basic
    statistics. These are the seven-number summaries.

    Parameters:
    df (pd.DataFrame): The DataFrame to summarize.
    numeric1 (str): The first numeric column for comparison.
    numeric2 (str): The second numeric column for comparison.

    Returns:
    pd.DataFrame: A DataFrame containing the summary statistics.
    """
    df = df.copy()

    df['diff'] = df[numeric2] - df[numeric1]
    summary = df.groupby('city')[['diff']].describe()

    return summary


def main():
    datasets = {
        'Seattle': {
            'domain': 'data.seattle.gov',
            'dataset_id': 'ium9-iqtc'
        },
        'San_Francisco': {
            'domain': 'data.sf.gov',
            'dataset_id': '8x25-yybr'
        }
    }
    where_clause = "start_date >= '2026-01-01T00:00:00' and " \
                   "start_date < '2100-01-01T00:00:00'"

    seattle_df = fetch_data(
        datasets['Seattle']['domain'],
        datasets['Seattle']['dataset_id'],
        limit=50,
        date=where_clause
    )
    san_francisco_df = fetch_data(
        datasets['San_Francisco']['domain'],
        datasets['San_Francisco']['dataset_id'],
        limit=100,
        date=where_clause
    )

    print(san_francisco_df['status'].unique())

    data_dimensions(seattle_df, 'Seattle')
    data_dimensions(san_francisco_df, 'San Francisco')

    seattle_df = data_standardization(seattle_df, 'Seattle')
    sf_df = data_standardization(san_francisco_df, 'San_Francisco').head(50)

    data_dimensions(seattle_df, 'Seattle')
    data_dimensions(san_francisco_df, 'San Francisco')

    combined_df = pd.concat(
        [seattle_df.assign(city='Seattle'),
         sf_df.assign(city='San_Francisco')],
        axis=0, ignore_index=True)

    os.makedirs('new data', exist_ok=True)
    seattle_df.to_csv('new data/seattle_closures.csv', index=False)
    sf_df.to_csv('new data/sf_closures.csv', index=False)
    combined_df.to_csv('new data/combined_closures.csv', index=False)

    seattle_places = (
        seattle_df['location'].value_counts().fillna(0).astype(int)
    )
    seattle_places.to_csv('new data/seattle_counts.csv', index=True)
    sf_places = sf_df['location'].value_counts().fillna(0).astype(int)
    sf_places.to_csv('new data/sf_counts.csv', index=True)

    category_comparison_df = category_comparison(combined_df, 'type')
    print(category_comparison_df)
    category_comparison_df.to_csv(
        'new data/category_comparison.csv',
        index=True
    )
    print(data_summary(combined_df, 'start date', 'end date'))


if __name__ == "__main__":
    main()
