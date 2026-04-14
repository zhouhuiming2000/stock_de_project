with source_data as (
    select * from {{ source('public', 'raw_stock_prices') }}
)

select
    -- Example: Rounding your prices for a cleaner view
    ticker,
    date,
    round(cast(close as numeric), 2) as closing_price_cleaned,
    volume
from source_data