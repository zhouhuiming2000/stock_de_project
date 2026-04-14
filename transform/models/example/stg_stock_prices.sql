{{ config(materialized='view') }}

with raw_data as (
    select * from {{ source('public', 'raw_stock_prices') }}
),

renamed as (
    select
        -- Casting to explicit types is safer for downstream tools
        cast(ticker as varchar) as stock_ticker,
        cast(date as date) as trading_date,
        cast(open as numeric(18, 4)) as open_price,
        cast(high as numeric(18, 4)) as high_price,
        cast(low as numeric(18, 4)) as low_price,
        cast(close as numeric(18, 4)) as close_price,
        cast(volume as bigint) as trading_volume
    from raw_data
)

select * from renamed