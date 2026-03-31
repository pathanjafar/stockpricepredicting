import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime
import warnings
warnings.filterwarnings('ignore')

# Heavy imports (TensorFlow, sklearn, fpdf) are loaded lazily inside
# the AI analysis button handler so the app starts instantly.

# --- 1. ENHANCED THEME & UI ---
st.set_page_config(page_title="AlphaForecaster Pro", layout="wide", page_icon="📈")

st.markdown("""
    <style>
    .stMetric { 
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: 1px solid #30363d; 
        border-radius: 12px; 
        padding: 20px; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .signal-card { 
        padding: 25px; 
        border-radius: 15px; 
        text-align: center; 
        color: white; 
        font-weight: bold; 
        font-size: 28px; 
        margin: 10px 0; 
        border: 2px solid rgba(255,255,255,0.1);
        box-shadow: 0 8px 16px rgba(0,0,0,0.3);
    }
    .buy { background: linear-gradient(45deg, #00c853, #b2ff59); color: #000; }
    .sell { background: linear-gradient(45deg, #d50000, #ff5252); }
    .hold { background: linear-gradient(45deg, #ffab00, #ffd740); color: #000; }
    .risk-high { background: linear-gradient(45deg, #ff1744, #ff5252); color: white; padding: 10px; border-radius: 8px; }
    .risk-medium { background: linear-gradient(45deg, #ff9100, #ffab00); color: white; padding: 10px; border-radius: 8px; }
    .risk-low { background: linear-gradient(45deg, #00e676, #69f0ae); color: black; padding: 10px; border-radius: 8px; }
    .portfolio-card {
        background: #1e1e1e;
        border-radius: 12px;
        padding: 15px;
        margin: 10px 0;
        border-left: 4px solid #667eea;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. ENHANCED SIDEBAR CONFIG ---
with st.sidebar:
    st.title("🎓 AlphaForecaster Pro")
    st.markdown("---")
    
    # Market Selection
    m1 = st.radio("🌍 Target Market", ["NSE (India)", "US Markets", "Global"])
    if m1 == "NSE (India)":
        s1 = st.text_input("Enter Symbol (e.g., RELIANCE)", "TCS").upper()
        ticker = f"{s1}.NS"
        curr = "₹"
    elif m1 == "US Markets":
        s1 = st.text_input("Enter Symbol (e.g., AAPL)", "TSLA").upper()
        ticker = s1
        curr = "$"
    else:
        s1 = st.text_input("Enter Symbol (e.g., TSLA)", "TSLA").upper()
        ticker = s1
        curr = "$"

    st.divider()
    
    # Advanced Options
    with st.expander("⚙️ Advanced Settings"):
        # Performance Mode
        st.subheader("⚡ Performance Mode")
        speed_preset = st.radio(
            "Choose Speed",
            ["⚡ Fast (1-2 min)", "⚖️ Balanced (3-4 min)", "🎯 Best Accuracy (5-7 min)"],
            index=0,
            help="Fast mode: 20 epochs, 30-day lookback | Balanced: 50/60 | Accurate: 80/90"
        )

        if "Fast" in speed_preset:
            default_epochs = 20
            default_lookback = 30
            batch_size = 64
        elif "Balanced" in speed_preset:
            default_epochs = 50
            default_lookback = 60
            batch_size = 32
        else:
            default_epochs = 80
            default_lookback = 90
            batch_size = 16

        data_range = st.selectbox("Historical Data Range", 
                                  ["1 Year", "2 Years", "3 Years", "5 Years", "Max"],
                                  index=1) # Changed default to 2 Years
        
        model_complexity = st.radio(
            "Model Complexity",
            ["Fast (Single Layer)", "Standard (Multi Layer)"],
            index=0 if "Fast" in speed_preset else 1,
            help="Fast model trains 50% quicker"
        )

        model_type = st.selectbox("Model Architecture", 
                                  ["GRU (Fast & Accurate)", "Standard LSTM", "Bidirectional LSTM", "Stacked LSTM"])
        
        epochs = st.select_slider("Training Epochs (Fine-tune)", options=[5, 10, 20, 50, 100], value=default_epochs)
        forecast_days = st.slider("Forecast Days", 7, 90, 30)
    
    st.divider()
    
    # Comparison
    compare_on = st.checkbox("📊 Benchmark Comparison")
    ticker2 = None
    if compare_on:
        bench = st.selectbox("Select Index", 
                            ["NIFTY 50 (^NSEI)", "S&P 500 (^GSPC)", 
                             "Nasdaq 100 (^NDX)", "Dow Jones (^DJI)"])
        ticker2 = bench.split('(')[-1].strip(')')
    
    st.divider()
    
    # Portfolio Tracker
    portfolio_on = st.checkbox("💼 Portfolio Tracker")
    portfolio_stocks = []
    if portfolio_on:
        num_stocks = st.number_input("Number of stocks", 1, 10, 3)
        for i in range(num_stocks):
            stock = st.text_input(f"Stock {i+1}", key=f"stock_{i}")
            if stock:
                portfolio_stocks.append(stock.upper())

# --- 3. ENHANCED DATA ENGINE ---
@st.cache_data(ttl=3600)
def load_data(symbol, range_type="3 Years"):
    try:
        range_map = {
            "1 Year": "1y",
            "2 Years": "2y",
            "3 Years": "3y",
            "5 Years": "5y",
            "Max": "max"
        }
        period = range_map.get(range_type, "3y")
        df = yf.download(symbol, period=period, progress=False, auto_adjust=True)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except: return None

@st.cache_data(ttl=3600)
def get_stock_info(symbol):
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        return info
    except:
        return {}

@st.cache_data(ttl=3600)
def calculate_technical_indicators(df):
    """Calculate technical indicators"""
    # Moving Averages
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    df['SMA_200'] = df['Close'].rolling(window=200).mean()
    
    # EMA
    df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
    df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()
    
    # MACD
    df['MACD'] = df['EMA_12'] - df['EMA_26']
    df['Signal_Line'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # Bollinger Bands
    df['BB_Middle'] = df['Close'].rolling(window=20).mean()
    bb_std = df['Close'].rolling(window=20).std()
    df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
    df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
    
    # Volatility
    df['Volatility'] = df['Close'].pct_change().rolling(window=20).std() * np.sqrt(252)
    
    return df

@st.cache_data(ttl=3600)
def calculate_risk_metrics(df):
    """Calculate risk metrics"""
    returns = df['Close'].pct_change().dropna()
    
    # Sharpe Ratio (assuming risk-free rate of 2%)
    excess_returns = returns - 0.02/252
    sharpe_ratio = np.sqrt(252) * excess_returns.mean() / returns.std()
    
    # Maximum Drawdown
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()
    
    # Value at Risk (95% confidence)
    var_95 = np.percentile(returns, 5)
    
    # Beta (if benchmark data available)
    volatility = returns.std() * np.sqrt(252)
    
    return {
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown * 100,
        'var_95': var_95 * 100,
        'volatility': volatility * 100
    }

# Load data
data = load_data(ticker, data_range)
comp_data = load_data(ticker2, data_range) if compare_on else None

# --- 4. MAIN INTERFACE ---
if data is not None:
    stock_info = get_stock_info(ticker)  # fetch only when data is available
    # Calculate indicators
    data = calculate_technical_indicators(data)
    risk_metrics = calculate_risk_metrics(data)
    
    # Header
    st.title(f"📈 {ticker} - AI Financial Intelligence Platform")
    
    # Company Info
    if stock_info:
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.markdown(f"**Company:** {stock_info.get('longName', s1)}")
            st.markdown(f"**Sector:** {stock_info.get('sector', 'N/A')}")
        with col_info2:
            st.markdown(f"**Industry:** {stock_info.get('industry', 'N/A')}")
            st.markdown(f"**Market Cap:** {curr}{stock_info.get('marketCap', 0):,.0f}")
        with col_info3:
            st.markdown(f"**52W High:** {curr}{stock_info.get('fiftyTwoWeekHigh', 0):.2f}")
            st.markdown(f"**52W Low:** {curr}{stock_info.get('fiftyTwoWeekLow', 0):.2f}")
    
    st.markdown("---")
    
    # Summary Metrics
    last_p = float(data['Close'].iloc[-1])
    delta = ((last_p - data['Close'].iloc[-2]) / data['Close'].iloc[-2]) * 100
    week_change = ((last_p - data['Close'].iloc[-5]) / data['Close'].iloc[-5]) * 100 if len(data) >= 5 else 0
    month_change = ((last_p - data['Close'].iloc[-21]) / data['Close'].iloc[-21]) * 100 if len(data) >= 21 else 0
    
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Current Price", f"{curr}{last_p:,.2f}", f"{delta:+.2f}%")
    c2.metric("Week Change", f"{week_change:+.2f}%")
    c3.metric("Month Change", f"{month_change:+.2f}%")
    c4.metric("RSI", f"{data['RSI'].iloc[-1]:.1f}")
    c5.metric("Volatility", f"{risk_metrics['volatility']:.2f}%")
    c6.metric("Sharpe Ratio", f"{risk_metrics['sharpe_ratio']:.2f}")

    # Tabs
    tabs = st.tabs([
        "📊 Market Analysis", 
        "📈 Technical Indicators", 
        "🧠 AI Prediction", 
        "⚠️ Risk Dashboard",
        "💼 Portfolio Tracker",
        "📄 Documentation"
    ])

    # --- TAB 1: MARKET ANALYSIS ---
    with tabs[0]:
        st.subheader("Historical Price & Volume Analysis")
        
        # Create subplot with price and volume
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            subplot_titles=('Price Movement', 'Trading Volume'),
            row_heights=[0.7, 0.3]
        )
        
        # Price chart with moving averages
        fig.add_trace(
            go.Scatter(x=data.index, y=data['Close'], name='Close Price',
                      line=dict(color='#00d4ff', width=2)),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=data.index, y=data['SMA_20'], name='SMA 20',
                      line=dict(color='orange', width=1, dash='dash')),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=data.index, y=data['SMA_50'], name='SMA 50',
                      line=dict(color='green', width=1, dash='dash')),
            row=1, col=1
        )
        
        # Volume
        # vectorized: True → 'green', False → 'red'
        colors = np.where(data['Close'].values >= np.roll(data['Close'].values, 1), 'green', 'red').tolist()
        colors[0] = 'green'
        
        fig.add_trace(
            go.Bar(x=data.index, y=data['Volume'], name='Volume',
                  marker=dict(color=colors, opacity=0.5)),
            row=2, col=1
        )
        
        fig.update_layout(
            template="plotly_dark",
            height=700,
            showlegend=True,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Comparison Chart
        if compare_on and comp_data is not None:
            st.subheader("Relative Performance vs Benchmark")
            n1 = (data['Close'] / data['Close'].iloc[0]) * 100
            n2 = (comp_data['Close'] / comp_data['Close'].iloc[0]) * 100
            
            fig_comp = go.Figure()
            fig_comp.add_trace(go.Scatter(x=data.index, y=n1, name=ticker, 
                                         line=dict(color='#00d4ff', width=3)))
            fig_comp.add_trace(go.Scatter(x=comp_data.index, y=n2, name=ticker2, 
                                         line=dict(color='#ff9e00', width=2, dash='dot')))
            fig_comp.update_layout(
                template="plotly_dark",
                height=400,
                yaxis_title="Normalized Price (%)",
                hovermode='x unified'
            )
            st.plotly_chart(fig_comp, use_container_width=True)

    # --- TAB 2: TECHNICAL INDICATORS ---
    with tabs[1]:
        st.subheader("Technical Analysis Dashboard")
        
        col_t1, col_t2 = st.columns(2)
        
        with col_t1:
            # RSI Chart
            fig_rsi = go.Figure()
            fig_rsi.add_trace(go.Scatter(x=data.index, y=data['RSI'], 
                                        name='RSI', line=dict(color='purple', width=2)))
            fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", 
                             annotation_text="Overbought")
            fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", 
                             annotation_text="Oversold")
            fig_rsi.update_layout(template="plotly_dark", height=300, 
                                 title="Relative Strength Index (RSI)")
            st.plotly_chart(fig_rsi, use_container_width=True)
            
            # MACD Chart
            fig_macd = go.Figure()
            fig_macd.add_trace(go.Scatter(x=data.index, y=data['MACD'], 
                                         name='MACD', line=dict(color='blue')))
            fig_macd.add_trace(go.Scatter(x=data.index, y=data['Signal_Line'], 
                                         name='Signal', line=dict(color='orange')))
            fig_macd.update_layout(template="plotly_dark", height=300, 
                                  title="MACD Indicator")
            st.plotly_chart(fig_macd, use_container_width=True)
        
        with col_t2:
            # Bollinger Bands
            fig_bb = go.Figure()
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_Upper'], 
                                       name='Upper Band', line=dict(color='red', dash='dash')))
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['Close'], 
                                       name='Close', line=dict(color='white')))
            fig_bb.add_trace(go.Scatter(x=data.index, y=data['BB_Lower'], 
                                       name='Lower Band', line=dict(color='green', dash='dash')))
            fig_bb.update_layout(template="plotly_dark", height=300, 
                                title="Bollinger Bands")
            st.plotly_chart(fig_bb, use_container_width=True)
            
            # Volatility Chart
            fig_vol = go.Figure()
            fig_vol.add_trace(go.Scatter(x=data.index, y=data['Volatility']*100, 
                                        name='Volatility', 
                                        fill='tozeroy',
                                        line=dict(color='cyan')))
            fig_vol.update_layout(template="plotly_dark", height=300, 
                                 title="Historical Volatility (%)",
                                 yaxis_title="Volatility %")
            st.plotly_chart(fig_vol, use_container_width=True)
        
        # Technical Signal Summary
        st.subheader("📊 Technical Signal Summary")
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        
        # RSI Signal
        rsi_current = data['RSI'].iloc[-1]
        with col_s1:
            if rsi_current > 70:
                st.markdown("**RSI:** 🔴 Overbought")
            elif rsi_current < 30:
                st.markdown("**RSI:** 🟢 Oversold")
            else:
                st.markdown("**RSI:** 🟡 Neutral")
        
        # MACD Signal
        with col_s2:
            macd_signal = "Bullish" if data['MACD'].iloc[-1] > data['Signal_Line'].iloc[-1] else "Bearish"
            emoji = "🟢" if macd_signal == "Bullish" else "🔴"
            st.markdown(f"**MACD:** {emoji} {macd_signal}")
        
        # MA Signal
        with col_s3:
            if data['Close'].iloc[-1] > data['SMA_50'].iloc[-1]:
                st.markdown("**MA:** 🟢 Above SMA50")
            else:
                st.markdown("**MA:** 🔴 Below SMA50")
        
        # BB Signal
        with col_s4:
            if data['Close'].iloc[-1] > data['BB_Upper'].iloc[-1]:
                st.markdown("**BB:** 🔴 Above Upper")
            elif data['Close'].iloc[-1] < data['BB_Lower'].iloc[-1]:
                st.markdown("**BB:** 🟢 Below Lower")
            else:
                st.markdown("**BB:** 🟡 In Range")

    # --- TAB 3: AI PREDICTION ---
    with tabs[2]:
        st.subheader("🧠 Deep Learning Prediction Engine")
        
        # Model Architecture Selection
        col_arch1, col_arch2 = st.columns(2)
        with col_arch1:
            st.markdown(f"""
            **Selected Architecture:** {model_type}
            - **Input Window:** 60 Days
            - **Dropout Rate:** 0.2
            - **Loss Function:** MSE
            - **Optimizer:** Adam
            - **Training Epochs:** {epochs}
            """)
        
        with col_arch2:
            st.markdown(f"""
            **Data Configuration:**
            - **Total Records:** {len(data)}
            - **Training Split:** 80%
            - **Validation Split:** 20%
            - **Forecast Horizon:** {forecast_days} Days
            """)
        
        # Initialize session state for caching
        if 'last_prediction' not in st.session_state:
            st.session_state.last_prediction = {}

        cache_key = f"{ticker}_{data_range}_{epochs}_{model_type}_{forecast_days}_{model_complexity}"
        
        if cache_key in st.session_state.last_prediction:
            st.info("♻️ Using cached prediction from this session!")
            cached_data = st.session_state.last_prediction[cache_key]
            show_cached = True
        else:
            show_cached = False

        jump_to_results = False
        if show_cached:
            if st.button("🔄 RE-RUN AI ANALYSIS", type="secondary", use_container_width=True):
                st.session_state.last_prediction.pop(cache_key, None)
                st.rerun()
            
            # Retrieve from cache
            c = cached_data
            train_preds, test_preds, y_test_actual = c['train_preds'], c['test_preds'], c['y_test_actual']
            rmse, mae, r2, mape = c['rmse'], c['mae'], c['r2'], c['mape']
            f_prices, f_dates = c['f_prices'], c['f_dates']
            history_data = c['history']
            rec, confidence = c['rec'], c['confidence']
            avg_f, trend_strength = c['avg_f'], c['trend_strength']
            historical_dates, errors, forecast_df = c['historical_dates'], c['errors'], c['forecast_df']
            jump_to_results = True
        else:
            if st.button("🚀 EXECUTE AI ANALYSIS", type="primary", use_container_width=True):
                with st.spinner("Initializing AI Engine... (Loading optimized modules)"):
                    from sklearn.preprocessing import MinMaxScaler
                    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
                    import tensorflow as tf
                    from tensorflow.keras.models import Sequential
                    from tensorflow.keras.layers import Dense, LSTM, GRU, Dropout, Bidirectional
                    from tensorflow.keras.callbacks import EarlyStopping
                
                with st.spinner("Training neural network... This may take a moment."):
                    # Data Preparation
                    scaler = MinMaxScaler(feature_range=(0,1))
                    scaled = scaler.fit_transform(data[['Close']].values)
                    win = default_lookback  # respects speed preset (30/60/90)
                    X, y = [], []
                    for i in range(win, len(scaled)):
                        X.append(scaled[i-win:i, 0])
                        y.append(scaled[i, 0])
                    X, y = np.array(X), np.array(y)
                    X = X.reshape(X.shape[0], X.shape[1], 1)
                    split = int(len(X) * 0.8)
                    X_train, X_test, y_train, y_test = X[:split], X[split:], y[:split], y[split:]
                    
                    # Model Building based on selection
                    if model_complexity == "Fast (Single Layer)":
                        if "GRU" in model_type:
                            model = Sequential([
                                GRU(units=32, return_sequences=False, input_shape=(win, 1)),
                                Dropout(0.2),
                                Dense(units=1)
                            ])
                        else:
                            model = Sequential([
                                LSTM(units=32, return_sequences=False, input_shape=(win, 1)),
                                Dropout(0.2),
                                Dense(units=1)
                            ])
                    elif model_type == "GRU (Fast & Accurate)":
                        model = Sequential([
                            GRU(50, return_sequences=True, input_shape=(win, 1)),
                            Dropout(0.2),
                            GRU(50, return_sequences=False),
                            Dropout(0.2),
                            Dense(25),
                            Dense(1)
                        ])
                    elif model_type == "Bidirectional LSTM":
                        model = Sequential([
                            Bidirectional(LSTM(50, return_sequences=True, input_shape=(win, 1))),
                            Dropout(0.2),
                            Bidirectional(LSTM(50, return_sequences=False)),
                            Dropout(0.2),
                            Dense(25),
                            Dense(1)
                        ])
                    elif model_type == "Stacked LSTM":
                        model = Sequential([
                            LSTM(100, return_sequences=True, input_shape=(win, 1)),
                            Dropout(0.3),
                            LSTM(50, return_sequences=True),
                            Dropout(0.2),
                            LSTM(50, return_sequences=False),
                            Dropout(0.2),
                            Dense(25),
                            Dense(1)
                        ])
                    else:  # Standard LSTM
                        model = Sequential([
                            LSTM(50, return_sequences=True, input_shape=(win, 1)),
                            Dropout(0.2),
                            LSTM(50, return_sequences=False),
                            Dropout(0.2),
                            Dense(25),
                            Dense(1)
                        ])
                    
                    model.compile(optimizer='adam', loss='mean_squared_error')
                    
                    # Training with enhanced progress
                    progress_container = st.container()
                    with progress_container:
                        stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
                        epoch_metric = stat_col1.empty()
                        loss_metric = stat_col2.empty()
                        time_metric = stat_col3.empty()
                        eta_metric = stat_col4.empty()
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                    
                    import time
                    start_time = time.time()
                    early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

                    import tensorflow as tf
                    class EnhancedCallback(tf.keras.callbacks.Callback):
                        def on_epoch_end(self, epoch, logs=None):
                            progress = (epoch + 1) / epochs
                            progress_bar.progress(progress)
                            elapsed = time.time() - start_time
                            eta = (elapsed / (epoch + 1)) * (epochs - epoch - 1)
                            epoch_metric.metric("Epoch", f"{epoch + 1}/{epochs}")
                            loss_metric.metric("Loss", f"{logs['loss']:.5f}")
                            time_metric.metric("Time", f"{int(elapsed)}s")
                            eta_metric.metric("ETA", f"{int(eta)}s")
                    
                    # Train model
                    history = model.fit(
                        X_train, y_train, 
                        epochs=epochs, 
                        batch_size=batch_size, 
                        verbose=0, 
                        validation_split=0.1,
                        callbacks=[EnhancedCallback(), early_stop]
                    )
                    
                    progress_bar.progress(1.0)
                    status_text.success(f"Training Complete! ✅ (Time: {int(time.time() - start_time)}s)")
                    
                    # Predictions
                    train_preds = scaler.inverse_transform(model.predict(X_train, verbose=0))
                    test_preds = scaler.inverse_transform(model.predict(X_test, verbose=0))
                    y_test_actual = scaler.inverse_transform(y_test.reshape(-1, 1))
                    
                    # Performance Metrics
                    rmse = np.sqrt(mean_squared_error(y_test_actual, test_preds))
                    mae = mean_absolute_error(y_test_actual, test_preds)
                    r2 = r2_score(y_test_actual, test_preds)
                    mape = np.mean(np.abs((y_test_actual - test_preds) / y_test_actual)) * 100
                    
                    # Future Prediction
                    lb = scaled[-win:].reshape(1, win, 1)
                    future = []
                    for _ in range(forecast_days):
                        p = model(lb, training=False).numpy()
                        future.append(p[0,0])
                        lb = np.append(lb[:, 1:, :], p.reshape(1,1,1), axis=1)
                    
                    f_prices = scaler.inverse_transform(np.array(future).reshape(-1,1))
                    f_dates = pd.date_range(data.index[-1], periods=forecast_days+1)[1:]
                    
                    # AI Decision Logic (Enhanced)
                    avg_f = np.mean(f_prices)
                    trend_strength = (avg_f - last_p) / last_p * 100
                    
                    if trend_strength > 5:
                        rec = f"Strong bullish momentum detected. Expected upside: {trend_strength:.2f}%"
                        confidence = "High" if r2 > 0.8 else "Moderate"
                    elif trend_strength < -5:
                        rec = f"Strong bearish momentum detected. Expected downside: {abs(trend_strength):.2f}%"
                        confidence = "High" if r2 > 0.8 else "Moderate"
                    elif trend_strength > 2:
                        rec = f"Moderate bullish trend. Expected upside: {trend_strength:.2f}%"
                        confidence = "Moderate"
                    elif trend_strength < -2:
                        rec = f"Moderate bearish trend. Expected downside: {abs(trend_strength):.2f}%"
                        confidence = "Moderate"
                    else:
                        rec = f"Sideways movement expected. Price range: ±{abs(trend_strength):.2f}%"
                        confidence = "Low"

                    historical_dates = data.index[split+win:]
                    errors = y_test_actual.flatten() - test_preds.flatten()
                    
                    forecast_df = pd.DataFrame({
                        'Date': f_dates,
                        'Predicted Price': f_prices.flatten(),
                        'Change from Today': f_prices.flatten() - last_p,
                        'Change %': ((f_prices.flatten() - last_p) / last_p * 100)
                    })

                    # Store history loss
                    history_data = {
                        'loss': [float(x) for x in history.history['loss']],
                        'val_loss': [float(x) for x in history.history['val_loss']] if 'val_loss' in history.history else []
                    }

                    # Save to cache
                    st.session_state.last_prediction[cache_key] = {
                        'train_preds': train_preds, 'test_preds': test_preds, 'y_test_actual': y_test_actual,
                        'rmse': rmse, 'mae': mae, 'r2': r2, 'mape': mape,
                        'f_prices': f_prices, 'f_dates': f_dates,
                        'history': history_data, 'rec': rec, 'confidence': confidence,
                        'avg_f': avg_f, 'trend_strength': trend_strength,
                        'historical_dates': historical_dates, 'errors': errors,
                        'forecast_df': forecast_df
                    }
                    
                    st.success("🎉 Analysis complete! Results cached for this session.")
                jump_to_results = True

        if jump_to_results:
            # Display Metrics
            st.subheader("📊 Model Performance Metrics")
            met_col1, met_col2, met_col3, met_col4 = st.columns(4)
            met_col1.metric("RMSE", f"{curr}{rmse:.2f}")
            met_col2.metric("MAE", f"{curr}{mae:.2f}")
            met_col3.metric("R² Score", f"{r2:.4f}")
            met_col4.metric("MAPE", f"{mape:.2f}%")
            
            st.subheader("🎯 AI Trading Signal")
            
            if trend_strength > 5:
                st.markdown('<div class="signal-card buy">🚀 STRONG BUY SIGNAL</div>', unsafe_allow_html=True)
            elif trend_strength < -5:
                st.markdown('<div class="signal-card sell">⚠️ STRONG SELL SIGNAL</div>', unsafe_allow_html=True)
            elif trend_strength > 2:
                st.markdown('<div class="signal-card buy">📈 MODERATE BUY</div>', unsafe_allow_html=True)
            elif trend_strength < -2:
                st.markdown('<div class="signal-card sell">📉 MODERATE SELL</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="signal-card hold">⚖️ HOLD / NEUTRAL</div>', unsafe_allow_html=True)
            
            col_rec1, col_rec2 = st.columns(2)
            with col_rec1:
                st.write(f"**AI Recommendation:** {rec}")
                st.write(f"**Confidence Level:** {confidence}")
            with col_rec2:
                st.write(f"**Current Price:** {curr}{last_p:.2f}")
                st.write(f"**Predicted Avg (30d):** {curr}{avg_f:.2f}")
            
            # Visualization
            st.subheader("📈 Prediction Visualization")
            fig_pred = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.08,
                subplot_titles=('Price Prediction', 'Prediction Error'),
                row_heights=[0.7, 0.3]
            )
            
            fig_pred.add_trace(
                go.Scatter(x=historical_dates, y=y_test_actual.flatten(),
                           name='Actual Price', line=dict(color='cyan', width=2)),
                row=1, col=1
            )
            fig_pred.add_trace(
                go.Scatter(x=historical_dates, y=test_preds.flatten(),
                           name='Predicted Price', line=dict(color='magenta', width=2)),
                row=1, col=1
            )
            fig_pred.add_trace(
                go.Scatter(x=f_dates, y=f_prices.flatten(),
                           name='Future Forecast', 
                           line=dict(color='yellow', width=3, dash='dash')),
                row=1, col=1
            )
            
            fig_pred.add_trace(
                go.Bar(x=historical_dates, y=errors, name='Prediction Error',
                      marker=dict(color=errors, colorscale='RdYlGn', cmid=0, showscale=True)),
                row=2, col=1
            )
            
            fig_pred.update_layout(template="plotly_dark", height=700, showlegend=True, hovermode='x unified')
            st.plotly_chart(fig_pred, use_container_width=True)
            
            # Forecast Table
            st.subheader("📅 Detailed Forecast Table")
            st.dataframe(forecast_df.style.format({
                'Predicted Price': f'{curr}{{:.2f}}',
                'Change from Today': f'{curr}{{:.2f}}',
                'Change %': '{:.2f}%'
            }), use_container_width=True)
            
            # Training History
            with st.expander("📊 View Training History"):
                fig_history = go.Figure()
                fig_history.add_trace(go.Scatter(y=history_data['loss'], name='Training Loss', line=dict(color='red')))
                if history_data['val_loss']:
                    fig_history.add_trace(go.Scatter(y=history_data['val_loss'], name='Validation Loss', line=dict(color='blue')))
                fig_history.update_layout(template="plotly_dark", title="Training & Validation Loss", xaxis_title="Epoch", yaxis_title="Loss", height=400)
                st.plotly_chart(fig_history, use_container_width=True)
            
            # Enhanced PDF Report
            def make_enhanced_pdf():
                from fpdf import FPDF
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Helvetica", 'B', 24)
                pdf.cell(0, 15, f"AI Stock Analysis Report", ln=True, align='C')
                pdf.set_font("Helvetica", 'B', 16)
                pdf.cell(0, 10, f"{ticker} - {datetime.date.today()}", ln=True, align='C')
                pdf.ln(10)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "Executive Summary", ln=True)
                pdf.set_font("Helvetica", size=10)
                pdf.multi_cell(0, 6, f"This report presents a comprehensive AI-driven analysis of {ticker} using deep learning techniques. The {model_type} architecture was trained on {len(data)} historical data points to forecast {forecast_days}-day price movements.")
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "Model Performance Metrics", ln=True)
                pdf.set_font("Helvetica", size=10)
                pdf.cell(0, 7, f"Root Mean Squared Error (RMSE): {curr}{rmse:.4f}", ln=True)
                pdf.cell(0, 7, f"Mean Absolute Error (MAE): {curr}{mae:.4f}", ln=True)
                pdf.cell(0, 7, f"R-Squared Score: {r2:.4f}", ln=True)
                pdf.cell(0, 7, f"Mean Absolute Percentage Error: {mape:.2f}%", ln=True)
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "AI Trading Signal", ln=True)
                pdf.set_font("Helvetica", 'B', 11)
                pdf.cell(0, 7, f"Recommendation: {rec}", ln=True)
                pdf.set_font("Helvetica", size=10)
                pdf.cell(0, 7, f"Confidence Level: {confidence}", ln=True)
                pdf.cell(0, 7, f"Expected Trend: {trend_strength:+.2f}%", ln=True)
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "Risk Assessment", ln=True)
                pdf.set_font("Helvetica", size=10)
                pdf.cell(0, 7, f"Sharpe Ratio: {risk_metrics['sharpe_ratio']:.2f}", ln=True)
                pdf.cell(0, 7, f"Maximum Drawdown: {risk_metrics['max_drawdown']:.2f}%", ln=True)
                pdf.cell(0, 7, f"Value at Risk (95%): {risk_metrics['var_95']:.2f}%", ln=True)
                pdf.cell(0, 7, f"Annualized Volatility: {risk_metrics['volatility']:.2f}%", ln=True)
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "Technical Indicators", ln=True)
                pdf.set_font("Helvetica", size=10)
                pdf.cell(0, 7, f"Current Price: {curr}{last_p:.2f}", ln=True)
                pdf.cell(0, 7, f"RSI (14): {data['RSI'].iloc[-1]:.2f}", ln=True)
                pdf.cell(0, 7, f"SMA 50: {curr}{data['SMA_50'].iloc[-1]:.2f}", ln=True)
                pdf.cell(0, 7, f"SMA 200: {curr}{data['SMA_200'].iloc[-1]:.2f}", ln=True)
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 14)
                pdf.cell(0, 10, "Price Forecast (Next 15 Days)", ln=True)
                pdf.set_font("Courier", size=9)
                pdf.cell(50, 6, "Date", border=1)
                pdf.cell(50, 6, "Predicted Price", border=1)
                pdf.cell(50, 6, "Change %", border=1, ln=True)
                
                for i in range(min(15, len(f_dates))):
                    pdf.cell(50, 6, f"{f_dates[i].date()}", border=1)
                    pdf.cell(50, 6, f"{curr}{f_prices[i][0]:.2f}", border=1)
                    change_pct = ((f_prices[i][0] - last_p) / last_p * 100)
                    pdf.cell(50, 6, f"{change_pct:+.2f}%", border=1, ln=True)
                
                pdf.ln(10)
                pdf.set_font("Helvetica", 'I', 8)
                pdf.multi_cell(0, 5, "Disclaimer: This report is generated by AI and is for informational purposes only. It should not be considered as financial advice. Please consult with a qualified financial advisor before making investment decisions.")
                return bytes(pdf.output())
            
            st.download_button(
                "📥 Download Comprehensive PDF Report",
                data=make_enhanced_pdf(),
                file_name=f"AI_Analysis_{s1}_{datetime.date.today()}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

    # --- TAB 4: RISK DASHBOARD ---
    with tabs[3]:
        st.subheader("⚠️ Risk Assessment Dashboard")
        
        # Risk Score Calculation
        risk_score = 0
        if risk_metrics['volatility'] > 40:
            risk_score += 3
        elif risk_metrics['volatility'] > 25:
            risk_score += 2
        else:
            risk_score += 1
        
        if risk_metrics['sharpe_ratio'] < 0:
            risk_score += 3
        elif risk_metrics['sharpe_ratio'] < 1:
            risk_score += 2
        else:
            risk_score += 1
        
        if abs(risk_metrics['max_drawdown']) > 30:
            risk_score += 3
        elif abs(risk_metrics['max_drawdown']) > 15:
            risk_score += 2
        else:
            risk_score += 1
        
        # Risk Level
        if risk_score >= 7:
            risk_level = "HIGH RISK"
            risk_class = "risk-high"
            risk_emoji = "🔴"
        elif risk_score >= 4:
            risk_level = "MEDIUM RISK"
            risk_class = "risk-medium"
            risk_emoji = "🟡"
        else:
            risk_level = "LOW RISK"
            risk_class = "risk-low"
            risk_emoji = "🟢"
        
        st.markdown(f'<div class="{risk_class}"><h2>{risk_emoji} {risk_level}</h2></div>', 
                   unsafe_allow_html=True)
        
        # Risk Metrics Display
        col_r1, col_r2, col_r3, col_r4 = st.columns(4)
        col_r1.metric("Sharpe Ratio", f"{risk_metrics['sharpe_ratio']:.2f}", 
                     "Higher is better")
        col_r2.metric("Max Drawdown", f"{risk_metrics['max_drawdown']:.2f}%",
                     "Lower is better")
        col_r3.metric("VaR (95%)", f"{risk_metrics['var_95']:.2f}%",
                     "Daily risk")
        col_r4.metric("Volatility", f"{risk_metrics['volatility']:.2f}%",
                     "Annual")
        
        st.markdown("---")
        
        # Returns Distribution
        col_d1, col_d2 = st.columns(2)
        
        with col_d1:
            returns = data['Close'].pct_change().dropna() * 100
            fig_dist = go.Figure()
            fig_dist.add_trace(go.Histogram(
                x=returns,
                nbinsx=50,
                name='Returns Distribution',
                marker=dict(color='lightblue', line=dict(color='white', width=1))
            ))
            fig_dist.update_layout(
                template="plotly_dark",
                title="Daily Returns Distribution",
                xaxis_title="Returns (%)",
                yaxis_title="Frequency",
                height=400
            )
            st.plotly_chart(fig_dist, use_container_width=True)
        
        with col_d2:
            # Drawdown Chart
            cumulative = (1 + data['Close'].pct_change()).cumprod()
            running_max = cumulative.cummax()
            drawdown = (cumulative - running_max) / running_max * 100
            
            fig_dd = go.Figure()
            fig_dd.add_trace(go.Scatter(
                x=data.index,
                y=drawdown,
                fill='tozeroy',
                name='Drawdown',
                line=dict(color='red')
            ))
            fig_dd.update_layout(
                template="plotly_dark",
                title="Drawdown Analysis",
                xaxis_title="Date",
                yaxis_title="Drawdown (%)",
                height=400
            )
            st.plotly_chart(fig_dd, use_container_width=True)
        
        # Risk Recommendations
        st.subheader("📋 Risk Management Recommendations")
        if risk_level == "HIGH RISK":
            st.warning("""
            ⚠️ **High Risk Warning:**
            - Consider reducing position size
            - Implement strict stop-loss orders
            - Diversify portfolio to reduce exposure
            - Monitor positions daily
            - Consider hedging strategies
            """)
        elif risk_level == "MEDIUM RISK":
            st.info("""
            ℹ️ **Moderate Risk Alert:**
            - Maintain reasonable position sizing
            - Set appropriate stop-loss levels
            - Regular portfolio rebalancing recommended
            - Monitor market conditions weekly
            """)
        else:
            st.success("""
            ✅ **Low Risk Profile:**
            - Stock shows stable characteristics
            - Standard position sizing acceptable
            - Continue regular monitoring
            - Suitable for long-term holding
            """)

    # --- TAB 5: PORTFOLIO TRACKER ---
    with tabs[4]:
        st.subheader("💼 Portfolio Performance Tracker")
        
        if portfolio_on and portfolio_stocks:
            portfolio_data = {}
            for stock in portfolio_stocks:
                # Add market suffix if needed
                if m1 == "NSE (India)" and not stock.endswith('.NS'):
                    stock_ticker = f"{stock}.NS"
                else:
                    stock_ticker = stock
                
                data_p = load_data(stock_ticker, "1 Year")
                if data_p is not None:
                    portfolio_data[stock] = {
                        'data': data_p,
                        'current': data_p['Close'].iloc[-1],
                        'change_1d': ((data_p['Close'].iloc[-1] - data_p['Close'].iloc[-2]) / 
                                     data_p['Close'].iloc[-2] * 100),
                        'change_1m': ((data_p['Close'].iloc[-1] - data_p['Close'].iloc[-21]) / 
                                     data_p['Close'].iloc[-21] * 100) if len(data_p) >= 21 else 0,
                        'change_ytd': ((data_p['Close'].iloc[-1] - data_p['Close'].iloc[0]) / 
                                      data_p['Close'].iloc[0] * 100)
                    }
            
            if portfolio_data:
                # Portfolio Summary
                st.markdown("### Portfolio Summary")
                for stock, info in portfolio_data.items():
                    with st.container():
                        col_p1, col_p2, col_p3, col_p4 = st.columns(4)
                        col_p1.markdown(f"**{stock}**")
                        col_p2.metric("Price", f"{curr}{info['current']:.2f}")
                        col_p3.metric("1D Change", f"{info['change_1d']:+.2f}%")
                        col_p4.metric("1M Change", f"{info['change_1m']:+.2f}%")
                        st.markdown("---")
                
                # Portfolio Comparison Chart
                st.markdown("### Relative Performance Comparison")
                fig_portfolio = go.Figure()
                
                for stock, info in portfolio_data.items():
                    normalized = (info['data']['Close'] / info['data']['Close'].iloc[0]) * 100
                    fig_portfolio.add_trace(go.Scatter(
                        x=info['data'].index,
                        y=normalized,
                        name=stock,
                        mode='lines'
                    ))
                
                fig_portfolio.update_layout(
                    template="plotly_dark",
                    height=500,
                    title="Normalized Portfolio Performance (Base = 100)",
                    xaxis_title="Date",
                    yaxis_title="Relative Performance",
                    hovermode='x unified'
                )
                st.plotly_chart(fig_portfolio, use_container_width=True)
                
                # Correlation Matrix
                st.markdown("### Portfolio Correlation Matrix")
                correlation_data = pd.DataFrame()
                for stock, info in portfolio_data.items():
                    correlation_data[stock] = info['data']['Close'].pct_change()
                
                corr_matrix = correlation_data.corr()
                
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.columns,
                    colorscale='RdBu',
                    zmid=0,
                    text=corr_matrix.values,
                    texttemplate='%{text:.2f}',
                    textfont={"size": 10},
                    colorbar=dict(title="Correlation")
                ))
                
                fig_corr.update_layout(
                    template="plotly_dark",
                    height=400,
                    title="Stock Correlation Matrix"
                )
                st.plotly_chart(fig_corr, use_container_width=True)
            else:
                st.info("Unable to load data for the specified stocks. Please check the symbols.")
        else:
            st.info("Enable Portfolio Tracker in the sidebar to monitor multiple stocks.")

    # --- TAB 6: DOCUMENTATION ---
    with tabs[5]:
        st.subheader("📚 Technical Documentation")
        
        with st.expander("🔬 Model Architecture Details", expanded=True):
            st.markdown("""
            ### Deep Learning Architecture
            
            This application uses advanced LSTM (Long Short-Term Memory) neural networks for time series prediction:
            
            **Standard LSTM:**
            - 2 LSTM layers (50 units each)
            - Dropout layers (0.2) for regularization
            - Dense layers for final prediction
            
            **Bidirectional LSTM:**
            - Processes sequences in both forward and backward directions
            - Better at capturing long-term dependencies
            - Higher computational cost but improved accuracy
            
            **Stacked LSTM:**
            - Multiple LSTM layers stacked (100, 50, 50 units)
            - Deeper architecture for complex pattern recognition
            - Best for volatile markets
            
            ### Training Process:
            1. Data normalization using MinMaxScaler
            2. Sequence creation with 60-day windows
            3. 80-20 train-test split
            4. Adam optimizer with MSE loss
            5. Dropout for overfitting prevention
            """)
        
        with st.expander("📊 Technical Indicators Explained"):
            st.markdown("""
            ### Moving Averages:
            - **SMA 20/50/200**: Simple Moving Averages for trend identification
            - **EMA 12/26**: Exponential Moving Averages for MACD calculation
            
            ### Momentum Indicators:
            - **RSI (Relative Strength Index)**: Measures overbought/oversold conditions (0-100)
              - Above 70: Overbought
              - Below 30: Oversold
            
            - **MACD**: Trend-following momentum indicator
              - Bullish: MACD above Signal Line
              - Bearish: MACD below Signal Line
            
            ### Volatility Indicators:
            - **Bollinger Bands**: Price volatility and trend strength
            - **Historical Volatility**: Annualized standard deviation of returns
            
            ### Risk Metrics:
            - **Sharpe Ratio**: Risk-adjusted returns (higher is better)
            - **Maximum Drawdown**: Largest peak-to-trough decline
            - **VaR (Value at Risk)**: Potential loss at 95% confidence
            """)
        
        with st.expander("⚠️ Disclaimer & Important Notes"):
            st.markdown("""
            ### Important Disclaimers:
            
            ⚠️ **This tool is for educational and informational purposes only.**
            
            - AI predictions are based on historical data and patterns
            - Past performance does not guarantee future results
            - Market conditions can change rapidly
            - Always conduct your own research
            - Consult with licensed financial advisors before investing
            - Never invest more than you can afford to lose
            
            ### Model Limitations:
            - Cannot predict black swan events
            - Accuracy decreases for longer forecasts
            - Works best in trending markets
            - May underperform in highly volatile conditions
            
            ### Data Sources:
            - Market data: Yahoo Finance (yfinance)
            - Updates: Real-time during market hours
            - Historical data: Up to max available period
            """)
        
        with st.expander("🚀 How to Use This Application"):
            st.markdown("""
            ### Step-by-Step Guide:
            
            1. **Select Market**: Choose NSE (India), US Markets, or Global
            2. **Enter Stock Symbol**: Input the ticker symbol (e.g., AAPL, TCS)
            3. **Configure Settings**: Adjust epochs, forecast days, and model type
            4. **Enable Features**: 
               - Benchmark comparison for relative performance
               - Portfolio tracker for multiple stocks
            5. **Analyze**: Navigate through different tabs:
               - Market Analysis: Historical data and comparisons
               - Technical Indicators: RSI, MACD, Bollinger Bands
               - AI Prediction: Run the neural network
               - Risk Dashboard: Assess investment risk
               - Portfolio Tracker: Monitor multiple positions
            6. **Download Report**: Generate comprehensive PDF analysis
            
            ### Tips for Best Results:
            - Use at least 2-3 years of data for training
            - Higher epochs = more training, but watch for overfitting
            - Compare predictions with technical indicators
            - Consider risk metrics before making decisions
            - Use ensemble approach: AI + Technical + Fundamental analysis
            """)

else:
    st.info("👈 Please enter a valid stock symbol in the sidebar to begin analysis.")
    st.markdown("""
    ### Welcome to AlphaForecaster Pro! 🚀
    
    This advanced AI-powered platform provides:
    - 🧠 Deep Learning price predictions
    - 📊 Comprehensive technical analysis
    - ⚠️ Risk assessment dashboard
    - 💼 Portfolio tracking
    - 📈 Benchmark comparisons
    - 📄 Professional PDF reports
    
    **Get Started:**
    1. Select your market (NSE/US/Global)
    2. Enter a stock symbol
    3. Configure your preferences
    4. Run the analysis!
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>AlphaForecaster Pro v2.0 | Powered by TensorFlow & Deep Learning</p>
    <p>⚠️ For Educational Purposes Only | Not Financial Advice</p>
</div>
""", unsafe_allow_html=True)