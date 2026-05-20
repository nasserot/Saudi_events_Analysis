# Saudi Events Sales Analytics Project

## Project Theme
You are junior data analysts for a Saudi entertainment operator managing events across Riyadh, Jeddah, Dammam, Khobar, Makkah, Madinah, and Abha.

## Dataset
File: `saudi_events_sales_raw.csv`

Rows: 113  
Columns: 16

The dataset is intentionally realistic and contains:
- Missing values
- Duplicate rows
- Mixed date formats
- Text mixed with numbers
- Invalid values
- Inconsistent city names
- Revenue mismatch issues

## Columns
- `event_id`: unique event/ticket category record ID
- `event_date`: date of the event
- `city`: Saudi city
- `venue`: event venue
- `event_type`: event category
- `ticket_category`: Standard, Premium, VIP
- `capacity`: available tickets for this category
- `tickets_sold`: tickets sold
- `ticket_price_sar`: ticket price in SAR
- `discount_pct`: discount percentage
- `marketing_channel`: acquisition channel
- `marketing_spend_sar`: marketing spend for the event/category
- `weather`: weather condition
- `customer_rating`: average customer rating
- `complaints`: number of complaints
- `reported_revenue_sar`: revenue reported by the system

##  Tasks
1. Load and inspect the CSV.
2. Find and explain data quality issues.
3. Clean text columns and data types.
4. Handle missing and invalid values.
5. Create business features:
   - calculated revenue
   - revenue difference
   - occupancy rate
   - net revenue after marketing
   - weekday/weekend
   - demand level
   - rating status
6. Answer business questions using Pandas groupby and filtering.
7. Build a final city dashboard table.
8. Write business recommendations.

