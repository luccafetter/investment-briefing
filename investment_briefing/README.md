# 📊 24/7 Investment Briefing System

Your personal investment analyst that works 24/7 in the cloud!

## ✨ Features

- 🌍 **Live Market Data** - Real-time tracking of major indices
- 🎯 **Smart Recommendations** - AI-powered BUY/SELL/HOLD signals
- 📊 **Sector Analysis** - Performance tracking across all sectors
- 🔄 **Auto-Updates** - Refreshes every 30 minutes automatically
- 📱 **Mobile Friendly** - Access from any device
- ☁️ **Cloud Hosted** - Works 24/7 even when your computer is off

## 🚀 Quick Start

### Deploy to Cloud (FREE)
See `DEPLOYMENT_GUIDE.md` for detailed instructions.

**Fastest way:**
1. Create account at https://render.com
2. Upload this project to GitHub
3. Deploy from GitHub repo
4. Get your personal investment dashboard URL!

### Test Locally
```bash
pip install -r requirements.txt
python app.py
```
Open: http://localhost:5000

## 📈 What It Analyzes

- **50+ Stocks**: Tech giants, growth stocks, blue chips
- **ETFs**: SPY, QQQ, sector ETFs
- **Crypto**: Bitcoin, Ethereum
- **Commodities**: Gold, Silver, Oil
- **7 Sectors**: Tech, Healthcare, Finance, Energy, Consumer, Industrials, Real Estate

## 🎯 How It Works

1. **Collects Data** - Fetches prices from Yahoo Finance every 30 min
2. **Analyzes** - Uses RSI, Moving Averages, momentum indicators
3. **Scores** - Rates each opportunity (High/Medium/Low confidence)
4. **Recommends** - Gives clear BUY/SELL/HOLD signals with reasons

## 📊 Dashboard Sections

### Market Overview
- Current sentiment (Bullish/Bearish)
- Major indices performance
- Daily changes

### Top Opportunities
- Best BUY signals (sorted by confidence)
- Price, momentum, RSI data
- Detailed reasons for each recommendation

### Sector Performance
- 30-day trends by sector
- Identify hot sectors

## ⚙️ Customization

Edit `app.py` to add your favorite stocks:

```python
watchlist = {
    'My Picks': ['YOUR', 'FAVORITE', 'STOCKS'],
    'Tech': ['AAPL', 'MSFT', 'GOOGL'],
}
```

## 💡 Tips

- Check dashboard every morning at 9 AM
- High confidence BUYs are your best opportunities
- Use sector analysis to identify trends
- Don't blindly follow - do your own research!

## ⚠️ Disclaimer

This tool is for educational purposes. Not financial advice. Always do your own research before investing.

## 📄 License

MIT License - Feel free to modify and use!

---

**Happy Investing! 🚀**
