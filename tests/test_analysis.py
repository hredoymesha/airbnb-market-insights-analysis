import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import analyze_airbnb_market as analysis


def listings(rows):
    columns = ["listing_id", "borough", "neighbourhood", "room_type", "price", "minimum_nights",
               "reviews_per_month", "availability_365"]
    return pd.DataFrame(rows, columns=columns)


SMALL = listings([
    (1, "North", "Hill", "Private room", 100, 2, 1.0, 0),
    (2, "North", "Hill", "Entire home/apt", 200, 4, 3.0, 100),
    (3, "North", "Dock", "Entire home/apt", 300, 3, 2.0, 200),
    (4, "South", "Park", "Private room", 50, 1, 0.0, 365),
])


def test_borough_summary_by_hand():
    table = analysis.summarise(SMALL, "borough", average_reviews_per_month=("reviews_per_month", "mean"))
    north = table.loc["North"]
    assert list(table.index) == ["North", "South"]  # most listings first
    assert north["listings"] == 3
    assert north["average_price"] == 200  # (100 + 200 + 300) / 3
    assert north["median_price"] == 200
    assert north["average_availability"] == 100  # (0 + 100 + 200) / 3
    assert north["pct_zero_availability"] == pytest.approx(33.33)  # 1 of 3
    assert north["average_reviews_per_month"] == 2
    assert table.loc["South", "pct_zero_availability"] == 0


def test_neighbourhood_ranking_skips_small_neighbourhoods():
    table = analysis.top_neighbourhoods(SMALL, min_listings=2)
    assert list(table.index) == [("North", "Hill")]  # Dock and Park have one listing each
    assert table.iloc[0]["median_price"] == 150  # middle of 100 and 200
    assert len(analysis.top_neighbourhoods(SMALL, min_listings=1, top=2)) == 2


def test_listings_without_a_price_are_left_out(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("listing_id,price\n1,0\n2,80\n", encoding="utf-8")
    assert list(analysis.load_listings(path)["listing_id"]) == [2]


def test_sample_file_is_what_the_readme_says():
    df = analysis.load_listings()
    assert len(df) == 1800 and df["listing_id"].is_unique
    assert set(df["borough"]) == {"Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"}
    assert df["price"].between(12, 800).all() and df["availability_365"].between(0, 365).all()
    assert not df.isna().any().any()


@pytest.fixture(scope="module")
def fresh(tmp_path_factory):
    out = tmp_path_factory.mktemp("outputs")
    analysis.main(out)
    return out


@pytest.mark.parametrize("name", ["borough_summary.csv", "room_type_summary.csv", "top_neighbourhoods_by_price.csv",
                                  "insights.md"])
def test_committed_outputs_are_up_to_date(fresh, name):
    committed = (ROOT / "outputs" / name).read_text(encoding="utf-8")
    assert (fresh / name).read_text(encoding="utf-8") == committed


def test_four_charts_are_drawn(fresh):
    charts = sorted(p.name for p in fresh.glob("*.png"))
    assert charts == ["availability_by_room_type.png", "average_price_by_borough.png",
                      "average_price_by_room_type.png", "listings_by_borough.png"]
    assert all((fresh / name).stat().st_size > 5000 for name in charts)
