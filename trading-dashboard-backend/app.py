from flask import Flask, jsonify
from flask_cors import CORS
import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for cross-domain requests

# MT5 account credentials - replace with your own
MT5_LOGIN = 12345678  # Your MT5 account number
MT5_PASSWORD = "your_password"  # Your MT5 password
MT5_SERVER = "your_broker_server"  # Your broker's server name

@app.route('/api/trading-data', methods=['GET'])
def get_trading_data():
    # Initialize MT5 connection
    if not mt5.initialize():
        print(f"MT5 initialization failed: {mt5.last_error()}")
        return jsonify({"error": "MT5 initialization failed", "code": mt5.last_error()})
    
    # Login to your MT5 account
    if not mt5.login(login=MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER):
        mt5.shutdown()
        print(f"MT5 login failed: {mt5.last_error()}")
        return jsonify({"error": "MT5 login failed", "code": mt5.last_error()})
    
    # Get today's date and past week
    today = datetime.now()
    past_week = today - timedelta(days=7)
    
    # Get closed orders/positions history
    orders = mt5.history_deals_get(past_week, today)
    
    if orders is None or len(orders) == 0:
        mt5.shutdown()
        return jsonify({"error": "No orders found", "code": mt5.last_error()})
    
    # Process orders into a DataFrame
    orders_df = pd.DataFrame(list(orders), columns=orders[0]._asdict().keys())
    
    # Group by day and calculate metrics
    orders_df['time'] = pd.to_datetime(orders_df['time'], unit='s')
    orders_df['date'] = orders_df['time'].dt.strftime('%a')  # Get day abbreviation
    
    # Initialize data for all days of the week
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    daily_data = {day: {'date': day, 'profit': 0.0, 'loss': 0.0, 'trades': 0, 'winRate': 0} for day in days}
    
    # Process the trading data by day
    for date, group in orders_df.groupby('date'):
        profit_deals = group[group['profit'] > 0]
        loss_deals = group[group['profit'] < 0]
        
        total_profit = profit_deals['profit'].sum() if not profit_deals.empty else 0
        total_loss = abs(loss_deals['profit'].sum()) if not loss_deals.empty else 0
        total_trades = len(group)
        win_rate = int((len(profit_deals) / total_trades * 100) if total_trades > 0 else 0)
        
        daily_data[date] = {
            'date': date,
            'profit': float(total_profit),
            'loss': float(total_loss),
            'trades': int(total_trades),
            'winRate': win_rate
        }
    
    # Convert to list and sort by day of week
    result = list(daily_data.values())
    day_order = {day: i for i, day in enumerate(days)}
    result.sort(key=lambda x: day_order[x['date']])
    
    # Shutdown MT5 connection
    mt5.shutdown()
    
    return jsonify(result)

@app.route('/api/trades', methods=['GET'])
def get_recent_trades():
    # Initialize MT5 connection
    if not mt5.initialize():
        return jsonify({"error": "MT5 initialization failed", "code": mt5.last_error()})
    
    # Login to your MT5 account
    if not mt5.login(login=MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER):
        mt5.shutdown()
        return jsonify({"error": "MT5 login failed", "code": mt5.last_error()})
    
    # Get today's date and past week
    today = datetime.now()
    past_day = today - timedelta(days=1)
    
    # Get closed orders/positions history
    orders = mt5.history_deals_get(past_day, today)
    
    if orders is None:
        mt5.shutdown()
        return jsonify([])  # Return empty array if no trades
    
    # Process orders into a list of trades
    trades = []
    for order in orders:
        order_dict = order._asdict()
        trade = {
            'time': datetime.fromtimestamp(order_dict['time']).strftime('%Y-%m-%d %H:%M'),
            'symbol': order_dict['symbol'],
            'type': 'Long' if order_dict['type'] == 0 else 'Short',
            'price_in': order_dict['price'],
            'price_out': order_dict['price'],  # Would need to match entry/exit in real implementation
            'profit': order_dict['profit']
        }
        trades.append(trade)
    
    # Shutdown MT5 connection
    mt5.shutdown()
    
    return jsonify(trades)

if __name__ == '__main__':
    app.run(debug=True, port=5000)