import pandas as pd
import numpy as np

df = pd.read_csv("saudi_events_sales_raw.csv")
df.head()
print(df.head(10))
print(df.tail(5))
print(df.shape)
print(df.columns.tolist())
df.info()
print(df.describe())
print(df.describe(include=['O']))

print("-----------------------------------------------data qualty check--------------------------------------------------------")

print(df.isnull().sum())

print(df.duplicated().sum())

print(df['city'].unique())

print(df['ticket_price_sar'].unique()[:10])

print(df['discount_pct'].unique()[:10])

print((df['tickets_sold'].astype(str).str.contains('-')).sum()) 

print(df[df['capacity'] <= 0].shape[0])

print(df[(df['customer_rating'] < 1) | (df['customer_rating'] > 5)].shape[0])

print(df[df['complaints'] < 0].shape[0])

print(df[df['marketing_spend_sar'] < 0].shape[0])

print("------------------------------Cleaning Step 1: Clean Text Columns------------------------------------------")
text_cols = ['city', 'venue', 'event_type', 'ticket_category', 'marketing_channel', 'weather']
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

df['city'] = df['city'].str.title()
df['marketing_channel'] = df['marketing_channel'].fillna("Unknown")
df['marketing_channel'] = df['marketing_channel'].replace('nan', 'Unknown')
print ("--------------------------Cleaning Step 2: Convert Types-------------------------------")
df['event_date'] = pd.to_datetime(df['event_date'], errors='coerce')
df['ticket_price_sar'] = df['ticket_price_sar'].astype(str).str.replace(r'[^\d\.]', '', regex=True)
df['ticket_price_sar'] = pd.to_numeric(df['ticket_price_sar'], errors='coerce')
df['discount_pct'] = df['discount_pct'].astype(str).str.replace('%', '').str.strip()
df['discount_pct'] = pd.to_numeric(df['discount_pct'], errors='coerce')

numeric_cols = ['capacity', 'tickets_sold', 'marketing_spend_sar', 'customer_rating', 'complaints', 'reported_revenue_sar']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

print("----------------------Cleaning Step 3: Handle Invalid Values-----------------------------")
df = df.drop_duplicates()

df.loc[df['tickets_sold'] < 0, 'tickets_sold'] = np.nan
df.loc[df['tickets_sold'] > df['capacity'], 'tickets_sold'] = np.nan
df.loc[df['capacity'] <= 0, 'capacity'] = np.nan
df.loc[(df['customer_rating'] < 1) | (df['customer_rating'] > 5), 'customer_rating'] = np.nan
df.loc[df['complaints'] < 0, 'complaints'] = np.nan
df.loc[df['marketing_spend_sar'] < 0, 'marketing_spend_sar'] = np.nan

df['customer_rating'] = df.groupby('city')['customer_rating'].transform(lambda x: x.fillna(x.median()))
df['customer_rating'] = df['customer_rating'].fillna(df['customer_rating'].median())
df['discount_pct'] = df['discount_pct'].fillna(0)
df['complaints'] = df['complaints'].fillna(0)
df['tickets_sold'] = df['tickets_sold'].fillna(df['tickets_sold'].median())
df['capacity'] = df['capacity'].fillna(df['capacity'].median())
df['marketing_spend_sar'] = df['marketing_spend_sar'].fillna(0)

print("---------------------------Feature Engineering-----------------------------")
df['calculated_revenue_sar'] = df['tickets_sold'] * df['ticket_price_sar'] * (1 - df['discount_pct'] / 100)
df['revenue_difference'] = df['reported_revenue_sar'] - df['calculated_revenue_sar']
df['occupancy_rate'] = df['tickets_sold'] / df['capacity']
df['net_revenue_after_marketing'] = df['calculated_revenue_sar'] - df['marketing_spend_sar']
df['weekday'] = df['event_date'].dt.day_name()
df['is_weekend'] = df['weekday'].isin(['Friday', 'Saturday'])

df['demand_level'] = np.where(df['occupancy_rate'] >= 0.85, 'High',
                     np.where(df['occupancy_rate'] >= 0.55, 'Medium', 'Low'))

df['rating_status'] = np.where(df['customer_rating'] >= 4.5, 'Excellent',
                       np.where(df['customer_rating'] < 3.8, 'Needs Review', 'Good'))

print("")


print(" -----------------------------Business Analysis Questions (City Performance)------------------------")
city_perf = df.groupby('city').agg({
    'tickets_sold': 'sum',
    'calculated_revenue_sar': 'sum',
    'customer_rating': 'mean',
    'occupancy_rate': 'mean'
}).reset_index()
print(city_perf)

print("----------------------- Venue Performance-------------------------------")
top_venues = df.groupby('venue')['calculated_revenue_sar'].sum().nlargest(5)
print(top_venues)

bottom_venues = df.groupby('venue')['customer_rating'].mean().nsmallest(5)
print(bottom_venues)
print("-------------------------------Event Type Performance-------------------------------")
best_occupancy_event = df.groupby('event_type')['occupancy_rate'].mean().idxmax()
print(best_occupancy_event)

highest_rev_event = df.groupby('event_type')['calculated_revenue_sar'].sum().idxmax()
print(highest_rev_event)
print("---------------------------------Marketing Channel-------------------------------------------")
marketing_perf = df.groupby('marketing_channel').agg({
    'calculated_revenue_sar': 'sum',
    'net_revenue_after_marketing': 'mean'
}).reset_index()
print(marketing_perf)

strongest_channel = marketing_perf.sort_values(by='net_revenue_after_marketing', ascending=False).iloc[0]['marketing_channel']
print(strongest_channel)

print("------------------------------------Operational Risk------------------------------")
operational_risk = df[
    (df['rating_status'] == 'Needs Review') | 
    (df['complaints'] >= 6) | 
    (df['occupancy_rate'] < 0.4)
]
print(operational_risk.shape[0])
print("--------------------------------------Revenue Validation--------------------------")
mismatches = df[df['revenue_difference'].abs() > 1]
print(mismatches.shape[0])
print(mismatches[['event_id', 'reported_revenue_sar', 'calculated_revenue_sar', 'revenue_difference']].head())
print("---------------------------------------Final Mini Dashboard in Pandas-----------------------")
dashboard = df.groupby('city').agg({
    'event_id': 'count',
    'tickets_sold': 'sum',
    'calculated_revenue_sar': 'sum',
    'customer_rating': 'mean',
    'occupancy_rate': 'mean',
    'complaints': 'sum',
    'net_revenue_after_marketing': 'mean'
}).rename(columns={'event_id': 'total_events'}).sort_values(by='calculated_revenue_sar', ascending=False)

print(dashboard)

print("-----------------------------------Final Business Recommendation-------------------------")
recommendation = """
Based on our data analytics, Riyadh and Jeddah emerged as the best-performing cities, driving the highest calculated revenue and ticket sales. 
Conversely, the weakest areas were identified in smaller regions with low occupancy rates and venues showing low customer ratings. 
The marketing analysis shows that Social Media and Influencer channels yielded the strongest net revenue after marketing spend, suggesting we should scale up budget allocation there. 
To improve data integrity, the company must immediately fix the revenue mismatch issue and standardize date/currency fields directly at the database entry level. 
Finally, adding extra columns such as 'Customer Demographics', 'Event Duration', and 'Repeat Buyer Indicator' would significantly strengthen future predictive AI modeling.
"""

print(recommendation)