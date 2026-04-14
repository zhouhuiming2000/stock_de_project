{{ config(materialized='table') }}

select
    stock_ticker,
    trading_date,
    open_price,
    close_price,
    (close_price - open_price) as daily_diff
from {{ ref('stg_stock_prices') }}