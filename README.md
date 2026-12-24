# Airbnb Market Insights Analysis

[![Tests](https://github.com/hredoymesha/airbnb-market-insights-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/hredoymesha/airbnb-market-insights-analysis/actions/workflows/tests.yml)

A small pandas analysis of 1,800 Airbnb listings in New York City. It compares the five boroughs and the three room types on price, number of listings and availability, and ranks neighbourhoods by median price.

The data is from 2019, so read the results as a snapshot of that year and not as today's market.

![Average price by borough](outputs/average_price_by_borough.png)

## What it found

- Manhattan and Brooklyn hold most of the listings: 800 and 769 of the 1,800.
- Manhattan is the most expensive borough at $170 a night on average (median $140).
- An entire home or apartment averages $187 a night, a private room $84.
- 36% of listings show no free nights in the year ahead. That can mean fully booked or a calendar the host has closed, so I don't read availability as demand.
- The 15 neighbourhoods with the highest median price are all in Manhattan. Financial District is first at $230.
- Staten Island has 8 listings in the sample, the Bronx 43 and shared rooms 48. Their averages are rough.

The full list is in [outputs/insights.md](outputs/insights.md), which the script rewrites on every run.

## The data

`data/airbnb_listings_sample.csv` is a sample of the public "New York City Airbnb Open Data" file (`AB_NYC_2019.csv`), which is built from Inside Airbnb listings data. The full file has 48,895 listings; the sample has 1,800.

Compared with the full file:

- Listing names, host names and host IDs are not included.
- Some columns are renamed: `neighbourhood_group` is `borough`, `id` is `listing_id`, `calculated_host_listings_count` is `host_listing_count`.
- `reviews_per_month` is 0 where the listing has no reviews.
- Prices run from $12 to $800 a night and minimum stays go up to 90 nights.

`availability_365` is the number of nights a listing can be booked in the next 365 days.

## Run it

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python src/analyze_airbnb_market.py
```

It rewrites everything in `outputs/`:

| File | What is in it |
| --- | --- |
| `borough_summary.csv` | Listings, average and median price, availability and reviews per borough |
| `room_type_summary.csv` | The same per room type, with average minimum stay |
| `top_neighbourhoods_by_price.csv` | The 15 neighbourhoods with the highest median price, among those with at least 8 listings |
| `insights.md` | The findings in plain sentences |
| four `.png` charts | Price and listings by borough, price and availability by room type |

`pct_zero_availability` in the two summaries is the share of listings with no bookable nights.

To run the tests:

```bash
pip install pytest
python -m pytest
```

## More charts

![Listings by borough](outputs/listings_by_borough.png)

![Average price by room type](outputs/average_price_by_room_type.png)

![Availability by room type](outputs/availability_by_room_type.png)

## Limits

- One city, one year, and 1,800 of roughly 49,000 listings.
- Prices are asking prices per night. The data has no bookings, so nothing here is revenue.
- Averages are pulled up by a few expensive listings, which is why the median is shown next to them.
- `latitude`, `longitude` and `host_listing_count` are in the file but not used yet. A map of prices would be the next thing to add.
