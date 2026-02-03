from flask import Flask, render_template, jsonify
import yfinance as yf
from datetime import datetime, timedelta
import json
import os
from threading import Thread
import time
import pandas as pd

app = Flask(__name__)

# Global variable to store latest briefing
latest_briefing = {
    'last_updated': None,
    'market_overview': {},
    'recommendations': [],
    'opportunities': [],
    'sector_analysis': {}
}

def fetch_market_data():
    """Fetch major market indices and trends"""
    try:
        indices = {
            'S&P 500': '^GSPC',
            'NASDAQ': '^IXIC',
            'DOW': '^DJI',
            'DAX': '^GDAXI',
            'FTSE 100': '^FTSE',
            'Gold': 'GC=F',
            'Bitcoin': 'BTC-USD'
        }
        
        market_data = {}
        
        for name, ticker in indices.items():
            try:
                stock = yf.Ticker(ticker)
                hist = stock.history(period='5d')
                
                if not hist.empty:
                    current_price = float(hist['Close'].iloc[-1])
                    prev_price = float(hist['Close'].iloc[-2]) if len(hist) > 1 else current_price
                    change = ((current_price - prev_price) / prev_price) * 100
                    
                    # Get 5-day trend
                    five_day_change = ((current_price - hist['Close'].iloc[0]) / hist['Close'].iloc[0]) * 100
                    
                    market_data[name] = {
                        'price': round(current_price, 2),
                        'change_1d': round(change, 2),
                        'change_5d': round(five_day_change, 2),
                        'trend': 'bullish' if change > 0 else 'bearish'
                    }
            except Exception as e:
                print(f"Error fetching {name}: {e}")
                continue
        
        return market_data
    except Exception as e:
        print(f"Error in fetch_market_data: {e}")
        return {}

def analyze_stock(ticker):
    """Analyze a stock and generate recommendation"""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period='30d')
        
        if hist.empty:
            return None
        
        current_price = float(hist['Close'].iloc[-1])
        
        # Calculate moving averages
        ma_5 = hist['Close'].tail(5).mean()
        ma_20 = hist['Close'].tail(20).mean()
        
        # Calculate RSI
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs)).iloc[-1] if not rs.empty else 50
        
        # Price change analysis
        price_change_5d = ((current_price - hist['Close'].iloc[-6]) / hist['Close'].iloc[-6]) * 100 if len(hist) > 5 else 0
        price_change_30d = ((current_price - hist['Close'].iloc[0]) / hist['Close'].iloc[0]) * 100
        
        # Volume analysis
        avg_volume = hist['Volume'].mean()
        recent_volume = hist['Volume'].tail(5).mean()
        volume_trend = 'high' if recent_volume > avg_volume * 1.2 else 'normal'
        
        # Generate recommendation
        score = 0
        reasons = []
        
        # Moving average signals
        if ma_5 > ma_20:
            score += 2
            reasons.append("Short-term uptrend (5-day MA > 20-day MA)")
        else:
            score -= 1
            reasons.append("Short-term downtrend")
        
        # RSI signals
        if rsi < 30:
            score += 2
            reasons.append(f"Oversold (RSI: {rsi:.1f})")
        elif rsi > 70:
            score -= 2
            reasons.append(f"Overbought (RSI: {rsi:.1f})")
        
        # Momentum
        if price_change_5d > 3:
            score += 1
            reasons.append(f"Strong 5-day momentum (+{price_change_5d:.1f}%)")
        elif price_change_5d < -3:
            score -= 1
            reasons.append(f"Negative momentum ({price_change_5d:.1f}%)")
        
        # Volume confirmation
        if volume_trend == 'high' and price_change_5d > 0:
            score += 1
            reasons.append("High volume confirms uptrend")
        
        # Determine recommendation
        if score >= 3:
            recommendation = "BUY"
            confidence = "High"
        elif score >= 1:
            recommendation = "BUY"
            confidence = "Medium"
        elif score <= -2:
            recommendation = "SELL"
            confidence = "Medium"
        else:
            recommendation = "HOLD"
            confidence = "Low"
        
        # Get stock info
        try:
            info = stock.info
            name = info.get('longName', ticker)
            sector = info.get('sector', 'Unknown')
        except:
            name = ticker
            sector = 'Unknown'
        
        return {
            'ticker': ticker,
            'name': name,
            'sector': sector,
            'current_price': round(current_price, 2),
            'change_5d': round(price_change_5d, 2),
            'change_30d': round(price_change_30d, 2),
            'rsi': round(rsi, 1),
            'recommendation': recommendation,
            'confidence': confidence,
            'reasons': reasons,
            'volume_trend': volume_trend
        }
    except Exception as e:
        print(f"Error analyzing {ticker}: {e}")
        return None

def find_opportunities():
    """Find investment opportunities across different categories"""
    opportunities = []
    
    # Popular stocks to analyze
    watchlist = {
        'Tech Giants': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META'],
        'Growth': ['TSLA', 'AMD', 'PLTR', 'SNOW', 'COIN'],
        'ETFs': ['SPY', 'QQQ', 'IWM', 'VTI', 'VOO'],
        'Dividend': ['JNJ', 'PG', 'KO', 'PEP', 'VZ'],
        'Crypto': ['BTC-USD', 'ETH-USD'],
        'Commodities': ['GLD', 'SLV', 'USO']
    }
    
    for category, tickers in watchlist.items():
        for ticker in tickers:
            analysis = analyze_stock(ticker)
            if analysis and analysis['recommendation'] == 'BUY':
                analysis['category'] = category
                opportunities.append(analysis)
    
    # Sort by confidence and momentum
    opportunities.sort(key=lambda x: (
        1 if x['confidence'] == 'High' else 0,
        x['change_5d']
    ), reverse=True)
    
    return opportunities[:15]  # Top 15 opportunities

def generate_sector_analysis():
    """Analyze performance by sector"""
    sector_etfs = {
        'Technology': 'XLK',
        'Healthcare': 'XLV',
        'Financials': 'XLF',
        'Energy': 'XLE',
        'Consumer': 'XLY',
        'Industrials': 'XLI',
        'Real Estate': 'XLRE'
    }
    
    sector_data = {}
    
    for sector, ticker in sector_etfs.items():
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period='30d')
            
            if not hist.empty:
                current = float(hist['Close'].iloc[-1])
                start = float(hist['Close'].iloc[0])
                change_30d = ((current - start) / start) * 100
                
                # Last 5 days
                if len(hist) > 5:
                    change_5d = ((current - hist['Close'].iloc[-6]) / hist['Close'].iloc[-6]) * 100
                else:
                    change_5d = 0
                
                sector_data[sector] = {
                    'change_5d': round(change_5d, 2),
                    'change_30d': round(change_30d, 2),
                    'trend': 'outperforming' if change_30d > 2 else 'underperforming' if change_30d < -2 else 'neutral'
                }
        except Exception as e:
            print(f"Error analyzing sector {sector}: {e}")
            continue
    
    return sector_data

def generate_briefing():
    """Generate complete investment briefing"""
    global latest_briefing
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Generating briefing...")
    
    try:
        # Fetch all data
        market_data = fetch_market_data()
        opportunities = find_opportunities()
        sector_analysis = generate_sector_analysis()
        
        # Generate market summary
        market_summary = {
            'sentiment': 'bullish' if sum(1 for v in market_data.values() if v.get('change_1d', 0) > 0) > len(market_data) / 2 else 'bearish',
            'indices': market_data
        }
        
        # Update global briefing
        latest_briefing = {
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'market_overview': market_summary,
            'recommendations': opportunities,
            'sector_analysis': sector_analysis
        }
        
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Briefing generated successfully!")
        print(f"  - Found {len(opportunities)} opportunities")
        print(f"  - Analyzed {len(sector_analysis)} sectors")
        
    except Exception as e:
        print(f"Error generating briefing: {e}")

def background_updater():
    """Background thread to update briefing every 30 minutes"""
    while True:
        try:
            generate_briefing()
            time.sleep(1800)  # 30 minutes
        except Exception as e:
            print(f"Error in background updater: {e}")
            time.sleep(60)  # Wait 1 minute before retrying

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/briefing')
def get_briefing():
    """API endpoint to get latest briefing"""
    return jsonify(latest_briefing)

@app.route('/api/refresh')
def refresh_briefing():
    """Force refresh the briefing"""
    Thread(target=generate_briefing).start()
    return jsonify({'status': 'Refreshing...', 'message': 'Briefing is being updated'})

if __name__ == '__main__':
    # Generate initial briefing
    print("Starting Investment Briefing System...")
    print("Generating initial briefing...")
    generate_briefing()
    
    # Start background updater
    print("Starting background updater (every 30 minutes)...")
    updater_thread = Thread(target=background_updater, daemon=True)
    updater_thread.start()
    
    # Start Flask app
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
