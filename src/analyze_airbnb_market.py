from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "airbnb_listings_sample.csv"
OUTPUT_DIR = ROOT / "outputs"


def load_font(size, bold=False):
    candidates = [
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
        "Arial Bold.ttf" if bold else "Arial.ttf",
        "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def money(value):
    return f"${value:,.0f}"


def draw_horizontal_bar_chart(title, subtitle, labels, values, output_path, value_prefix="", value_suffix=""):
    width, height = 1280, 760
    image = Image.new("RGB", (width, height), "#f8fbfd")
    draw = ImageDraw.Draw(image)

    title_font = load_font(38, bold=True)
    subtitle_font = load_font(22)
    label_font = load_font(22)
    value_font = load_font(21, bold=True)
    footer_font = load_font(18)

    draw.text((52, 42), title, fill="#172033", font=title_font)
    draw.text((52, 94), subtitle, fill="#607083", font=subtitle_font)

    left = 330
    right = 1120
    top = 160
    bottom = 660
    chart_width = right - left
    row_count = max(len(labels), 1)
    row_gap = 18
    bar_height = max(28, int((bottom - top - row_gap * (row_count - 1)) / row_count))
    max_value = max(values) if values else 1

    for index, (label, value) in enumerate(zip(labels, values)):
        y = top + index * (bar_height + row_gap)
        bar_width = int((value / max_value) * chart_width) if max_value else 0

        draw.rounded_rectangle((left, y, left + chart_width, y + bar_height), radius=8, fill="#e8eef5")
        draw.rounded_rectangle((left, y, left + bar_width, y + bar_height), radius=8, fill="#0f6fb4")

        clean_label = str(label)
        if len(clean_label) > 24:
            clean_label = clean_label[:21] + "..."
        draw.text((52, y + 3), clean_label, fill="#26364a", font=label_font)

        value_text = f"{value_prefix}{value:,.0f}{value_suffix}"
        draw.text((left + bar_width + 16, y + 4), value_text, fill="#172033", font=value_font)

    draw.text((52, 706), "Generated from sample Airbnb listing data", fill="#6b7888", font=footer_font)
    image.save(output_path)


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    df = pd.read_csv(DATA_FILE)

    numeric_columns = [
        "price",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "availability_365",
        "host_listing_count",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    df = df[(df["price"] > 0) & (df["price"] <= 800)].copy()
    df["estimated_booked_days"] = 365 - df["availability_365"]
    df["estimated_market_value"] = df["price"] * df["estimated_booked_days"]

    borough_summary = (
        df.groupby("borough")
        .agg(
            listings=("listing_id", "count"),
            average_price=("price", "mean"),
            median_price=("price", "median"),
            average_availability=("availability_365", "mean"),
            average_reviews_per_month=("reviews_per_month", "mean"),
            estimated_market_value=("estimated_market_value", "sum"),
        )
        .round(2)
        .sort_values("listings", ascending=False)
    )

    room_type_summary = (
        df.groupby("room_type")
        .agg(
            listings=("listing_id", "count"),
            average_price=("price", "mean"),
            median_price=("price", "median"),
            average_availability=("availability_365", "mean"),
            average_minimum_nights=("minimum_nights", "mean"),
            estimated_market_value=("estimated_market_value", "sum"),
        )
        .round(2)
        .sort_values("listings", ascending=False)
    )

    neighbourhood_summary = (
        df.groupby(["borough", "neighbourhood"])
        .agg(
            listings=("listing_id", "count"),
            median_price=("price", "median"),
            average_price=("price", "mean"),
            average_availability=("availability_365", "mean"),
            average_reviews_per_month=("reviews_per_month", "mean"),
        )
        .round(2)
        .query("listings >= 8")
        .sort_values(["median_price", "listings"], ascending=[False, False])
        .head(15)
    )

    borough_summary.to_csv(OUTPUT_DIR / "borough_summary.csv")
    room_type_summary.to_csv(OUTPUT_DIR / "room_type_summary.csv")
    neighbourhood_summary.to_csv(OUTPUT_DIR / "top_neighbourhoods_by_price.csv")

    price_chart = borough_summary.sort_values("average_price", ascending=True)
    draw_horizontal_bar_chart(
        "Average Price by Borough",
        "Average nightly price in USD",
        price_chart.index.tolist(),
        price_chart["average_price"].tolist(),
        OUTPUT_DIR / "average_price_by_borough.png",
        value_prefix="$",
    )

    listings_chart = borough_summary.sort_values("listings", ascending=True)
    draw_horizontal_bar_chart(
        "Listings by Borough",
        "Number of listings in the cleaned sample",
        listings_chart.index.tolist(),
        listings_chart["listings"].tolist(),
        OUTPUT_DIR / "listings_by_borough.png",
    )

    availability_chart = room_type_summary.sort_values("average_availability", ascending=True)
    draw_horizontal_bar_chart(
        "Availability by Room Type",
        "Average available days per year",
        availability_chart.index.tolist(),
        availability_chart["average_availability"].tolist(),
        OUTPUT_DIR / "availability_by_room_type.png",
        value_suffix=" days",
    )

    room_price_chart = room_type_summary.sort_values("average_price", ascending=True)
    draw_horizontal_bar_chart(
        "Average Price by Room Type",
        "Average nightly price in USD",
        room_price_chart.index.tolist(),
        room_price_chart["average_price"].tolist(),
        OUTPUT_DIR / "average_price_by_room_type.png",
        value_prefix="$",
    )

    most_listings = borough_summary["listings"].idxmax()
    highest_price = borough_summary["average_price"].idxmax()
    strongest_room_type = room_type_summary["estimated_market_value"].idxmax()
    highest_availability = room_type_summary["average_availability"].idxmax()
    top_neighbourhood = neighbourhood_summary.index[0]
    top_neighbourhood_row = neighbourhood_summary.iloc[0]

    insights = f"""# Airbnb Market Insights

This project analyzes a cleaned sample of Airbnb listings to compare prices, availability, room types, and neighborhood-level patterns.

## Key Findings

- {most_listings} has the largest number of listings in the sample.
- {highest_price} has the highest average listing price at {money(borough_summary.loc[highest_price, "average_price"])}.
- {strongest_room_type} has the strongest estimated market value in this sample.
- {highest_availability} has the highest average availability, which may indicate more open inventory or lower booking pressure.
- {top_neighbourhood[1]} in {top_neighbourhood[0]} has the highest median price among neighborhoods with at least 8 listings, at {money(top_neighbourhood_row["median_price"])}.

## Business Interpretation

This type of analysis can help a property host, analyst, or market researcher understand where listings are concentrated, how price differs by area, and how room type affects availability.

## Method Note

Estimated market value is calculated as `price * (365 - availability_365)`. It is not confirmed revenue. It is a simple comparison metric for a portfolio-style analysis.
"""
    (OUTPUT_DIR / "insights.md").write_text(insights, encoding="utf-8")

    print("Airbnb market analysis complete.")
    print(f"Rows analyzed: {len(df):,}")
    print(f"Output folder: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
