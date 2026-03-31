# 📈 AlphaForecaster Pro - Professional Financial Intelligence Platform

An enterprise-grade AI-powered stock market analysis and prediction application using advanced deep learning (LSTM/GRU) with a premium B2B SaaS aesthetic. Optimized for high-contrast, professional light mode with "Financial Terminal" grade visualizations and risk metrics.

## ✨ v2.0 Professional Modernization

- **Premium Typography**: Leverages **Inter** for UI and **JetBrains Mono** for data density and ticker clarity.
- **Enterprise Palette**: Deep Slate core theme with authoritative financial-grade Emerald and Rose accents.
- **B2B SaaS Aesthetic**: Modern 16px corner radiuses, soft architectural layering, and "Apple-style" segmented controls.
- **Professional Visualization**: Monochrome-first data lines for maximum hierarchy, with muted secondary indicators.

## 🌟 Core Features

### 1. **Deep Learning Forecasting**
- **Architecture Options**: GRU (Fast), Standard LSTM, Bidirectional (Temporal Consistency), and Stacked (Deep Pattern Recognition).
- **Configurations**: Flexible training epochs (5-100), adjustable window periods, and forecast horizons up to 90 days.
- **Performance**: RMSE, MAE, R², and MAPE tracking with training/validation loss curves.

### 2. **Advanced Technical Indicators**
- **Trend**: SMA 20, 50, 200 and moving average crossovers.
- **Momentum**: RSI (14) with zone overlays and MACD with histogram signal tracking.
- **Volatility**: Bollinger Bands (20, 2σ) and Annualized Volatility tracking.
- **Unified Insights**: Real-time signal summary (Overbought/Oversold/Bullish/Bearish) as high-contrast chips.

### 3. **Risk Analysis Dashboard**
- **Quant Metrics**: Sharpe Ratio, Maximum Drawdown, and 95% Value at Risk (VaR).
- **Visual Risk**: Daily returns distribution histograms and cumulative drawdown charts.
- **Risk Scoring**: Automated ranking logic (Low/Medium/High) with contextual strategy recommendations.

### 4. **Portfolio Tracker**
- Add up to 10 stocks simultaneously.
- Relative performance indexing (Base 100).
- Cross-ticker correlation matrices for diversification analysis.
- Instant P&L overview (1D, 1M, YTD returns).

### 5. **Executive Reporting**
- Generate dynamic PDF reports containing executive summaries, risk scores, forecast tables, and technical snapshots.
- Automated data sourcing from Yahoo Finance.

## 🚀 Installation & Usage

### Prerequisites
1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Run the Application
```bash
streamlit run main.py
```

### How to Use
1. **Select Market**: Choose from NSE (India), US Markets, or Global in the sidebar.
2. **Enter Symbol**: Input a valid ticker (e.g., `AAPL`, `MSFT`, `TCS`).
3. **Run AI Analysis**: Navigate to the "AI Prediction" tab and execute the neural network training.
4. **Docs**: Consult the "Docs" tab for detailed definitions of all technical and risk metrics.

## 🔗 Technical Stack
- **Frontend**: Streamlit (Modernized with Custom CSS)
- **Deep Learning**: TensorFlow / Keras
- **Data Engine**: yfinance (Yahoo Finance API)
- **Visuals**: Plotly (Custom Financial Template)
- **Analytics**: scikit-learn, pandas, numpy
- **PDF Engine**: FPDF

## 🔐 Disclaimer
This application is for **educational and informational purposes only**. AI-generated forecasts are based on historical price patterns and cannot account for macro events or black swan instances. **Not financial advice.**

---
**Version**: 2.0  
**Status**: Stable  
**Built for**: Premium Financial Performance Tracking
