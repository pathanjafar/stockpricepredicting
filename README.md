# 📈 AlphaForecaster Pro - Advanced Stock Prediction Platform

An enhanced AI-powered stock market analysis and prediction application using deep learning (LSTM neural networks) with comprehensive technical analysis and risk assessment.

## 🌟 New Features Added

### 1. **Enhanced Model Architecture Options**
- **Standard LSTM**: Basic 2-layer architecture
- **Bidirectional LSTM**: Processes data in both directions for better pattern recognition
- **Stacked LSTM**: 3-layer deep architecture for complex market patterns

### 2. **Comprehensive Technical Analysis**
- **Moving Averages**: SMA 20, 50, 200
- **Momentum Indicators**: RSI, MACD with signal line
- **Volatility Analysis**: Bollinger Bands, Historical Volatility
- **Visual Technical Dashboard**: Interactive charts for all indicators

### 3. **Advanced Risk Assessment Dashboard**
- **Sharpe Ratio**: Risk-adjusted return measurement
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Value at Risk (VaR)**: 95% confidence loss estimation
- **Volatility Analysis**: Annualized volatility tracking
- **Risk Score**: Automated risk level classification (Low/Medium/High)
- **Returns Distribution**: Histogram of daily returns
- **Drawdown Chart**: Visual representation of portfolio declines

### 4. **Portfolio Tracking System**
- Monitor multiple stocks simultaneously
- Relative performance comparison
- Correlation matrix between portfolio stocks
- Individual stock metrics (1D, 1M, YTD changes)
- Normalized performance visualization

### 5. **Enhanced Data Visualization**
- Subplot charts combining price and volume
- Color-coded volume bars (green/red)
- MACD with signal line crossovers
- Bollinger Bands overlay
- Prediction vs Actual comparison
- Training loss visualization
- Multiple interactive Plotly charts

### 6. **Improved Performance Metrics**
- **RMSE**: Root Mean Squared Error
- **MAE**: Mean Absolute Error
- **R² Score**: Coefficient of determination
- **MAPE**: Mean Absolute Percentage Error
- Training and validation loss tracking

### 7. **Advanced Trading Signals**
- 5-tier signal system: Strong Buy, Moderate Buy, Hold, Moderate Sell, Strong Sell
- Confidence level indicators (High/Moderate/Low)
- Trend strength calculation
- Signal based on R² score validation

### 8. **Enhanced PDF Reports**
- Executive summary
- Complete performance metrics
- Risk assessment section
- Technical indicators snapshot
- 15-day forecast table
- Professional formatting
- Comprehensive disclaimer

### 9. **Extended Configuration Options**
- Flexible data range selection (1Y, 2Y, 3Y, 5Y, Max)
- Multiple market support (NSE India, US, Global)
- Adjustable training epochs (5-100)
- Extended forecast horizon (7-90 days)
- Benchmark comparison with major indices

### 10. **User Interface Improvements**
- Gradient-styled metric cards
- Enhanced color schemes
- Professional risk level indicators
- Organized tab structure
- Responsive layout
- Progress indicators during training
- Toast notifications

### 11. **Company Information Display**
- Company name and sector
- Industry classification
- Market capitalization
- 52-week high/low prices
- Pulled from Yahoo Finance API

### 12. **Detailed Documentation Tab**
- Model architecture explanations
- Technical indicators guide
- Risk metrics definitions
- Usage instructions
- Disclaimers and limitations

## 📊 Technical Improvements

### Data Processing
- Improved data validation
- Better error handling
- Cached data loading for performance
- Multi-column index handling

### Model Enhancements
- Three different LSTM architectures
- Configurable dropout rates
- Validation split during training
- Training history tracking
- Improved prediction accuracy

### Visualization
- Plotly subplots for combined views
- Customizable color schemes
- Dark theme consistency
- Hover information
- Responsive charts

## 🚀 Installation & Usage

### Prerequisites
```bash
pip install -r requirements.txt
```

### Run the Application
```bash
streamlit run enhanced_stock_predictor.py
```

### How to Use

1. **Select Market**: Choose between NSE (India), US Markets, or Global
2. **Enter Symbol**: Input stock ticker (e.g., AAPL, TSLA, TCS)
3. **Configure Settings**:
   - Data range (1-5 years or max)
   - Model architecture
   - Training epochs
   - Forecast horizon
4. **Optional Features**:
   - Enable benchmark comparison
   - Add portfolio tracking
5. **Navigate Tabs**:
   - Market Analysis: Historical charts
   - Technical Indicators: RSI, MACD, etc.
   - AI Prediction: Run deep learning model
   - Risk Dashboard: Assess investment risk
   - Portfolio Tracker: Monitor multiple stocks
   - Documentation: Learn about features
6. **Download Report**: Generate PDF analysis

## 📈 Prediction Process

1. **Data Collection**: Downloads historical data from Yahoo Finance
2. **Feature Engineering**: Calculates technical indicators
3. **Data Preparation**: 
   - Normalizes prices using MinMaxScaler
   - Creates 60-day sequences
   - 80-20 train-test split
4. **Model Training**: 
   - Trains selected LSTM architecture
   - Monitors training progress
   - Validates on test set
5. **Prediction**:
   - Forecasts future prices
   - Calculates confidence levels
   - Generates trading signals
6. **Analysis**:
   - Computes performance metrics
   - Assesses risks
   - Creates visualizations

## ⚠️ Important Notes

### Limitations
- AI predictions based on historical patterns only
- Cannot predict unexpected market events
- Accuracy decreases for longer forecast horizons
- Performance varies by market conditions

### Best Practices
- Use at least 2-3 years of data
- Compare AI signals with technical indicators
- Consider fundamental analysis
- Implement proper risk management
- Never invest more than you can afford to lose

### Recommended Settings
- **Conservative**: 20-30 epochs, 7-14 day forecast
- **Balanced**: 30-50 epochs, 15-30 day forecast
- **Aggressive**: 50-100 epochs, 30-60 day forecast

## 🔧 Technical Stack

- **Frontend**: Streamlit
- **ML Framework**: TensorFlow/Keras
- **Data**: Yahoo Finance (yfinance)
- **Visualization**: Plotly
- **Analysis**: scikit-learn, pandas, numpy
- **Reports**: FPDF

## 📝 Comparison: Original vs Enhanced

| Feature | Original | Enhanced |
|---------|----------|----------|
| Model Types | 1 (Standard LSTM) | 3 (Standard, Bidirectional, Stacked) |
| Technical Indicators | None | 9+ indicators |
| Risk Metrics | None | 4 comprehensive metrics |
| Performance Metrics | RMSE only | RMSE, MAE, R², MAPE |
| Portfolio Tracking | No | Yes, multi-stock |
| Data Range Options | Fixed | Flexible (1Y-Max) |
| Trading Signals | 3 levels | 5 levels with confidence |
| Visualizations | Basic | Advanced with subplots |
| PDF Report Sections | 3 | 7 comprehensive |
| Risk Assessment | No | Complete dashboard |
| Company Info | No | Yes, detailed |
| Documentation | Basic | Comprehensive |

## 🎯 Use Cases

1. **Day Traders**: Short-term predictions with technical indicators
2. **Swing Traders**: Medium-term forecasts with risk metrics
3. **Investors**: Long-term analysis with portfolio tracking
4. **Students**: Learning tool for ML and finance
5. **Researchers**: Testing different LSTM architectures

## 🔐 Disclaimer

This application is for **educational and informational purposes only**. It is NOT financial advice. Always:
- Conduct thorough research
- Consult licensed financial advisors
- Consider your risk tolerance
- Diversify investments
- Use stop-loss orders

## 📧 Support

For issues or questions:
1. Check the Documentation tab in the app
2. Review technical indicator definitions
3. Understand model limitations
4. Test with different settings

## 🔄 Future Enhancements (Potential)

- Real-time data streaming
- Sentiment analysis from news
- Multi-asset comparison
- Options pricing models
- Backtesting capabilities
- Custom indicator creation
- API integration for alerts
- Machine learning ensemble methods

## 📜 License

Educational use only. Not for commercial trading without proper disclaimers and compliance.

---

**Version**: 2.0  
**Last Updated**: 2024  
**Built with**: ❤️ and Deep Learning
