# Cấu hình database
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'brainiac_db',
    'user': 'username',
    'password': 'password'
}

# Cấu hình data source
DATA_SOURCES = {
    'yahoo_finance': True,
    'alpha_vantage': False,
    'quandl': True
}

# Cấu hình backtest
BACKTEST_CONFIG = {
    'initial_capital': 1000000,
    'commission': 0.001,
    'slippage': 0.0005
}