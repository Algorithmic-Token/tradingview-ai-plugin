# Setup & Configuration Guide

## Initial Setup Steps

### Step 1: Choose Your Implementation Path

Before configuring, decide which approach you'll use:

- **Path 1**: Pure Pine Script (no external AI)
- **Path 2**: Webhook + AI Integration (full setup)
- **Path 3**: Hybrid (gradual complexity)

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed comparison.

---

## Pine Script Indicator Setup

### Installation on TradingView

1. **Open TradingView Pine Editor**
   - Go to [TradingView.com](https://www.tradingview.com)
   - Click menu → Pine Editor (or press Alt+E)

2. **Create New Indicator Script**
   - Click "New" → Select "Indicator"
   - Give it a name (e.g., "AI Trading Indicator")

3. **Copy the Code**
   - Open `pine-script/indicator.pine` from this repo
   - Copy all the code

4. **Paste Into Editor**
   - Paste into the Pine Editor window
   - Click "Save" or Ctrl+S

5. **Add to Your Chart**
   - Click "Add to Chart" button
   - Indicator appears on your chart

### Configuration Parameters

Once added, customize these inputs:

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| Length | 14 | 5-50 | Period for calculations |
| Sensitivity | Medium | Low/Med/High | Signal sensitivity |
| Show Alerts | true | true/false | Display alert conditions |
| Alert Threshold | 0.5 | 0-1 | Signal strength required |

**How to Modify:**
1. Right-click on indicator name on chart
2. Select "Settings"
3. Adjust parameters in "Inputs" tab
4. Click "OK"

---

## Webhook Setup (For Path 2 & 3)

### Prerequisites

- Python 3.8+ installed
- pip package manager
- OpenAI or Anthropic API key (get from their websites)
- A server or cloud hosting (AWS Lambda, Heroku, VPS)
- ngrok or similar for local testing (optional)

### Step 1: Set Up Webhook Receiver

#### Option A: Local Testing with ngrok

1. **Install ngrok**
   ```bash
   # Download from https://ngrok.com/download
   # Or using package manager: choco install ngrok (Windows)
   ```

2. **Start ngrok**
   ```bash
   ngrok http 5000
   ```
   This exposes your local Flask server to the internet

3. **Note the webhook URL**
   ```
   https://[random].ngrok.io/webhook
   ```

#### Option B: Deploy to Cloud

**AWS Lambda (Recommended):**
1. Create AWS account
2. Use `webhook/handler.py` as Lambda function
3. Create API Gateway trigger
4. Use the API endpoint as webhook URL

**Heroku:**
1. Create Heroku account
2. Deploy webhook folder
3. Use Heroku app URL as webhook endpoint

### Step 2: Install Python Dependencies

```bash
# Navigate to webhook directory
cd webhook

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure API Keys

1. **Get your API keys:**
   - OpenAI: https://platform.openai.com/api-keys
   - Anthropic: https://console.anthropic.com/

2. **Create `.env` file in webhook folder:**
   ```
   OPENAI_API_KEY=sk-...your-key...
   ANTHROPIC_API_KEY=sk-ant-...your-key...
   WEBHOOK_SECRET=your-secret-key
   MODEL_CHOICE=openai  # or anthropic
   ```

3. **Never commit `.env` to Git!**
   - It's in `.gitignore` already

### Step 4: Run Locally

```bash
python handler.py
```

Output:
```
 * Running on http://127.0.0.1:5000
```

### Step 5: Configure Pine Script Webhook

1. **In Pine Script settings, add:**
   ```
   Webhook URL: https://[your-url]/webhook
   Webhook Secret: [your-secret-from-.env]
   ```

2. **Test alert:**
   - Create a simple condition that triggers
   - Check webhook logs for incoming data
   - Verify AI response in console

---

## TradingView Alert Configuration

### Setting Up Alerts

1. **Open Indicator Settings**
   - Right-click indicator → Settings

2. **Find Alert Conditions Section**
   - Look for "Alert on Buy Signal" / "Alert on Sell Signal"
   - Enable the ones you want

3. **Create Alert in TradingView**
   - Click Alert button (bell icon) on toolbar
   - Select "Indicator Alert"
   - Choose your indicator
   - Select signal type (Buy/Sell/Both)

4. **Configuration Options:**
   - **Alert Type**: Once per bar, Once per bar close, Every time
   - **Show popup**: Yes/No
   - **Send email**: Yes/No
   - **Send SMS**: Yes/No (Premium only)
   - **Webhook URL**: Your webhook receiver URL
   - **Webhook Message**: `{message}` variable expansion

### Alert Message Template

For webhook integration, use this format:

```
{
  "symbol": "{{exchange}}:{{ticker}}",
  "price": {{close}},
  "previous_close": {{previous_close}},
  "volume": {{volume}},
  "time": "{{time}}",
  "signal": "buy",
  "indicator_name": "AI Trading Indicator",
  "chart_url": "{{chart_url}}"
}
```

---

## Testing Your Setup

### Backtesting (Pine Script)

1. Open indicator on a chart
2. Click Strategy Tester in Pine Editor
3. Select "Strategy" version of your script
4. Set date range (minimum 1 year of data)
5. Click "Start Backtest"
6. Review metrics:
   - Win Rate
   - Profit Factor
   - Sharpe Ratio
   - Max Drawdown

### Paper Trading

1. Switch to a paper trading account or demo
2. Enable live alerts on your indicator
3. Monitor for at least 2-4 weeks
4. Track all signals and outcomes
5. Document performance

### Webhook Testing

Test with curl or Postman:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "price": 150.50,
    "signal": "buy",
    "time": "2024-02-13T14:30:00Z"
  }'
```

Expected response:
```json
{
  "status": "success",
  "action": "BUY",
  "confidence": 0.87,
  "reasoning": "...",
  "next_levels": {...}
}
```

---

## Troubleshooting

### Pine Script Issues

**"Script has errors" message:**
- Check Pine Script version (should be v5)
- Look at error details
- Verify bracket matching
- Check variable names for typos

**Alert not triggering:**
- Verify condition logic
- Check if alert is actually created in TradingView
- Look at script logs for calculation issues

### Webhook Issues

**Webhook not receiving data:**
- Verify webhook URL is correct
- Check if webhook server is running
- Look at server logs for incoming requests
- Test with curl command above

**AI API errors:**
- Verify API key is correct
- Check API quota/credits
- Look at error messages in logs
- Try different AI model

**Performance issues:**
- Add caching to webhook handler
- Limit indicators on chart
- Reduce calculation frequency
- Use specific timeframes only

---

## Next Steps

1. ✅ Install and configure for your chosen path
2. ✅ Run backtests on historical data
3. ✅ Paper trade for 1-2 months
4. ✅ Document performance
5. ✅ Refine parameters based on results
6. ✅ Start live trading small position

---

## Need Help?

- Check [FAQ.md](FAQ.md) for common questions
- Review [API.md](API.md) for technical details
- Open an issue on GitHub
- Join trading communities for discussion

**Happy trading!**
