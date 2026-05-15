# Airbnb Market Insights

This project analyzes a cleaned sample of Airbnb listings to compare prices, availability, room types, and neighborhood-level patterns.

## Key Findings

- Manhattan has the largest number of listings in the sample.
- Manhattan has the highest average listing price at $170.
- Entire home/apt has the strongest estimated market value in this sample.
- Shared room has the highest average availability, which may indicate more open inventory or lower booking pressure.
- Financial District in Manhattan has the highest median price among neighborhoods with at least 8 listings, at $230.

## Business Interpretation

This type of analysis can help a property host, analyst, or market researcher understand where listings are concentrated, how price differs by area, and how room type affects availability.

## Method Note

Estimated market value is calculated as `price * (365 - availability_365)`. It is not confirmed revenue. It is a simple comparison metric for a portfolio-style analysis.
