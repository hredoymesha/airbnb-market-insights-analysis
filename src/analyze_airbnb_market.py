"""Summarise the New York City Airbnb sample: listing counts, prices and availability.

Run it from anywhere:  python src/analyze_airbnb_market.py
It rewrites the tables, the charts and insights.md in outputs/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw straight to files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "airbnb_listings_sample.csv"
OUTPUT_DIR = ROOT / "outputs"

MIN_LISTINGS = 8  # neighbourhoods with fewer listings are left out of the price ranking
SMALL_GROUP = 50  # groups below this get a warning in insights.md
BLUE = "#0f6fb4"
GREY = "#607083"

# the font that ships with matplotlib, so the charts look the same on every computer
plt.rcParams["font.family"] = "DejaVu Sans"


def load_listings(path=DATA_FILE):
    df = pd.read_csv(path)
    # a listing without a price cannot be compared with the others
    return df[df["price"] > 0].copy()


def summarise(df, by, **extra):
    """One row per group: number of listings, what they cost and how open their calendars are."""
    table = df.groupby(by).agg(
        listings=("listing_id", "count"),
        average_price=("price", "mean"),
        median_price=("price", "median"),
        average_availability=("availability_365", "mean"),
        pct_zero_availability=("availability_365", lambda days: (days == 0).mean() * 100),
        **extra,
    )
    return table.round(2).sort_values("listings", ascending=False)


def top_neighbourhoods(df, min_listings=MIN_LISTINGS, top=15):
    table = df.groupby(["borough", "neighbourhood"]).agg(
        listings=("listing_id", "count"),
        median_price=("price", "median"),
        average_price=("price", "mean"),
        average_availability=("availability_365", "mean"),
        average_reviews_per_month=("reviews_per_month", "mean"),
    )
    table = table[table["listings"] >= min_listings].round(2)
    return table.sort_values(["median_price", "listings"], ascending=False).head(top)


def bar_chart(title, subtitle, values, path, counts=None, label="{:,.0f}"):
    """Horizontal bars, largest at the top. With counts, each name carries its number of listings."""
    values = values.sort_values()
    names = list(values.index)
    if counts is not None:
        names = [f"{name} ({counts[name]:,})" for name in names]
        subtitle += " Number of listings in brackets."
    fig, ax = plt.subplots(figsize=(10, 5.6))
    bars = ax.barh(names, values.to_numpy(), color=BLUE)
    ax.bar_label(bars, labels=[label.format(v) for v in values], padding=6, fontweight="bold")
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=30)
    ax.text(0, 1.03, subtitle, transform=ax.transAxes, color=GREY, fontsize=11)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.xaxis.set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=11)
    ax.margins(x=0.12)
    fig.tight_layout()
    fig.savefig(path, dpi=130, metadata={"Software": None})
    plt.close(fig)


def write_insights(df, boroughs, rooms, hoods, path):
    first, second = boroughs.index[0], boroughs.index[1]
    dearest = boroughs["average_price"].idxmax()
    home, private = rooms.loc["Entire home/apt"], rooms.loc["Private room"]
    zero = (df["availability_365"] == 0).mean()
    (hood_borough, hood), hood_row = hoods.index[0], hoods.iloc[0]
    lines = [
        "# Airbnb listings in New York City: what the 2019 sample shows",
        "",
        f"Written by `src/analyze_airbnb_market.py` from `data/airbnb_listings_sample.csv` ({len(df):,} listings).",
        "",
        f"- {first} has the most listings ({boroughs.loc[first, 'listings']:,}), then {second} "
        f"({boroughs.loc[second, 'listings']:,}).",
        f"- {dearest} is the most expensive borough: ${boroughs.loc[dearest, 'average_price']:,.0f} a night on average, "
        f"median ${boroughs.loc[dearest, 'median_price']:,.0f}.",
        f"- An entire home or apartment costs ${home['average_price']:,.0f} a night on average, "
        f"a private room ${private['average_price']:,.0f}.",
        f"- {zero:.0%} of listings show no free nights in the year ahead. That can mean fully booked, or a calendar "
        "the host has closed, so availability on its own says little about demand.",
        f"- Among neighbourhoods with at least {MIN_LISTINGS} listings, {hood} ({hood_borough}) has the highest "
        f"median price, ${hood_row['median_price']:,.0f}.",
    ]
    if set(hoods.index.get_level_values("borough")) == {hood_borough}:
        lines.append(f"- All {len(hoods)} neighbourhoods at the top of that ranking are in {hood_borough}.")
    small = [f"{name} ({n:,})" for table in (boroughs, rooms) for name, n in table["listings"].items() if n < SMALL_GROUP]
    if small:
        lines.append(f"- Few listings, so treat these averages as rough: {', '.join(small)}.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(output_dir=OUTPUT_DIR):
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    df = load_listings()

    boroughs = summarise(df, "borough", average_reviews_per_month=("reviews_per_month", "mean"))
    rooms = summarise(df, "room_type", average_minimum_nights=("minimum_nights", "mean"))
    hoods = top_neighbourhoods(df)

    for table, name in [(boroughs, "borough_summary"), (rooms, "room_type_summary"), (hoods, "top_neighbourhoods_by_price")]:
        table.to_csv(output_dir / f"{name}.csv", lineterminator="\n")

    bar_chart("Average price by borough", "Average nightly price in USD.", boroughs["average_price"],
              output_dir / "average_price_by_borough.png", counts=boroughs["listings"], label="${:,.0f}")
    bar_chart("Listings by borough", "Listings in the sample.", boroughs["listings"],
              output_dir / "listings_by_borough.png")
    bar_chart("Availability by room type", "Average free nights in the year ahead.", rooms["average_availability"],
              output_dir / "availability_by_room_type.png", counts=rooms["listings"], label="{:,.0f} nights")
    bar_chart("Average price by room type", "Average nightly price in USD.", rooms["average_price"],
              output_dir / "average_price_by_room_type.png", counts=rooms["listings"], label="${:,.0f}")

    write_insights(df, boroughs, rooms, hoods, output_dir / "insights.md")

    print(f"Listings analysed: {len(df):,}")
    print(f"Output folder: {output_dir}")


if __name__ == "__main__":
    main()
