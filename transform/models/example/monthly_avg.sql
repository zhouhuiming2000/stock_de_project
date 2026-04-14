{{ config(materialized='table') }}


select
    stock_ticker,
    date_trunc('month', trading_date) as month,
    avg(close_price) as avg_monthly_price
from {{ ref('stg_stock_prices') }} -- This creates a dependency chain
group by 1, 2