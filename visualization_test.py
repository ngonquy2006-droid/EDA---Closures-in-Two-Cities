# Najat Alnuaimi
# CSE 163, Section AD
# Test the monthly counts, street counts, and duration charts.

import os
import tempfile

import pandas as pd

from visualization import monthly_counts, plot_duration, plot_duration_comparison, street_counts


def test_duration_plots() -> None:
    """Check that single-city and comparison duration plots are saved."""
    seattle_data = pd.DataFrame({
        'duration hours': [24.0, 168.0, None, 720.0]
    })
    sf_data = pd.DataFrame({
        'duration hours': [0.0, 6.0, 24.0, 48.0]
    })

    with tempfile.TemporaryDirectory() as tmp_dir:
        plot_duration(seattle_data, 'Seattle', tmp_dir)
        seattle_path = os.path.join(tmp_dir, 'Seattle_duration.png')
        assert os.path.exists(seattle_path)
        assert os.path.getsize(seattle_path) > 0

        plot_duration_comparison(seattle_data, sf_data, tmp_dir)
        comparison_path = os.path.join(tmp_dir, 'Duration_comparison.png')
        assert os.path.exists(comparison_path)
        assert os.path.getsize(comparison_path) > 0


def main() -> None:
    """Check monthly counts, street counts, and duration visualizations."""
    data = pd.DataFrame({
        'start date': pd.to_datetime([
            '2026-01-01', '2026-01-03', '2026-03-01', '2026-12-01'
        ]),
        'location': ['Pine St', 'Pine St', None, 'Oak St']
    })

    expected_months = [2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1]
    assert monthly_counts(data).tolist() == expected_months
    assert street_counts(data).to_dict() == {'Pine St': 2, 'Oak St': 1}

    test_duration_plots()
    print('Visualization tests passed.')


if __name__ == '__main__':
    main()
