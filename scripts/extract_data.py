import yfinance as yf
import pandas as pd
from sqlalchemy import create_engine, inspect, text # 导入 text 用于执行 SQL
import sys

def fetch_and_save_stock(ticker):
    """
    抓取指定股票数据并存入 PostgreSQL，具备去重和标准化功能。
    """
    print(f"=== 开始处理股票: {ticker} ===")
    
    # 1. Extraction (提取)
    # 抓取最近 30 天的数据
    data = yf.download(ticker, period="30d", interval="1d")
    
    if data.empty:
        print(f"警告: 未能抓取到 {ticker} 的数据。")
        return

    # 2. Transformation (标准化转换)
    data.reset_index(inplace=True)
    # rename columns to a consistent format
    data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns]
    data.columns = data.columns.str.lower()
    
    # 标准化列名映射
    cols_map = {'date': 'date', 'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close', 'volume': 'volume'}
    data = data[list(cols_map.keys())].rename(columns=cols_map)
    
    
    # 添加标识列和提取时间戳（DE 的良好习惯）
    data['ticker'] = ticker
    data['extracted_at'] = pd.Timestamp.now()

    # 3. RAM 层去重 (防止 API 返回重复行)
    data = data.drop_duplicates(subset=['date', 'ticker'])

    # 4. Connection (数据库连接)
    # 注意：如果在 Docker 内部运行（Airflow），host 应该用 'postgres'
    # 如果是在本地终端调试，host 应该用 'localhost'
    # 这里我们做一个简单的逻辑判断
    db_host = 'postgres' if 'docker' in sys.argv else 'localhost'
    engine = create_engine(f'postgresql://de_user:de_password@{db_host}:5432/stock_db')
    inspector = inspect(engine)
    # 5. Load (加载 - 先删后插模式)
    try:
        with engine.begin() as conn:
            if inspector.has_table('raw_stock_prices'):
                print("表 raw_stock_prices 已存在，准备清理旧数据...")
            # 幂等性保障：先删除该 ticker 现有的数据，再重新插入
            #print(f"正在清理数据库中旧的 {ticker} 数据...")
                conn.execute((text(f"DELETE FROM raw_stock_prices WHERE ticker = '{ticker}'")))
            
            # 写入数据
            data.to_sql('raw_stock_prices', conn, if_exists='append', index=False)
            
        print(f"成功！已存入 {len(data)} 条 {ticker} 的记录。")
    except Exception as e:
        print(f"数据库操作失败: {e}")

if __name__ == "__main__":
    
    tickers = ["TSLA", "AAPL"]
    for t in tickers:
        fetch_and_save_stock(t)