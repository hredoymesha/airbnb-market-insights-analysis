# Airbnb Market Insights Analysis

This is a beginner-friendly business analytics portfolio project. It analyzes a cleaned sample of Airbnb listing data to understand pricing, availability, room type, and neighborhood patterns.

## Project Goal

The goal is to turn listing data into simple business insights that could support pricing comparison, market research, and short-term rental planning.

## Business Questions

- Which borough has the most listings?
- Which borough has the highest average price?
- Which room types have the highest availability?
- Which room types show stronger market value?
- Which neighborhoods show higher median prices?

## Tools Used

- Python
- Pandas
- Pillow
- CSV data
- PNG charts

## Project Structure

```text
data/
  airbnb_listings_sample.csv
src/
  analyze_airbnb_market.py
outputs/
  borough_summary.csv
  room_type_summary.csv
  top_neighbourhoods_by_price.csv
  insights.md
  average_price_by_borough.png
  listings_by_borough.png
  availability_by_room_type.png
  average_price_by_room_type.png
```

## How to Run

From this project folder:

```bash
pip install -r requirements.txt
python src/analyze_airbnb_market.py
```

The script creates summary tables, business insights, and PNG charts inside the `outputs` folder.

## Example Outputs

### Average Price by Borough

![Average Price by Borough](outputs/average_price_by_borough.png)

### Listings by Borough

![Listings by Borough](outputs/listings_by_borough.png)

### Availability by Room Type

![Availability by Room Type](outputs/availability_by_room_type.png)

### Average Price by Room Type

![Average Price by Room Type](outputs/average_price_by_room_type.png)

## Key Skills Demonstrated

- Data cleaning
- KPI calculation
- Grouped analysis
- Business insight writing
- Portfolio-ready reporting

## Disclaimer

This project uses sample data for portfolio and learning purposes. The results should be interpreted as a demonstration of analysis workflow, not as current market advice.
