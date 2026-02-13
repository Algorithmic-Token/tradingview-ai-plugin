"""
TradingView AI Webhook Handler
Receives alert signals from Pine Script and processes them with AI
"""

from flask import Flask, request, jsonify
import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration from environment variables
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'your-secret-key')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
MODEL_CHOICE = os.getenv('MODEL_CHOICE', 'openai')  # 'openai' or 'anthropic'

# ============================================================================
# WEBHOOK ENDPOINT - Main entry point
# ============================================================================

@app.route('/webhook', methods=['POST', 'GET'])
def handle_alert():
    """
    Main webhook endpoint that receives alerts from TradingView
    
    Expected POST data format:
    {
        "symbol": "BTC",
        "price": 42500.50,
        "signal": "buy",
        "rsi": 35.2,
        "strength": 0.75,
        "timestamp": "2024-02-13T14:30:00Z"
    }
    """
    
    try:
        # Handle GET request (TradingView test)
        if request.method == 'GET':
            return jsonify({
                "status": "webhook_active",
                "message": "Webhook is running and ready to receive alerts",
                "timestamp": datetime.now().isoformat()
            }), 200
        
        # Handle POST request
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        logger.info(f"Received alert: {data}")
        
        # Extract key information
        symbol = data.get('symbol', 'UNKNOWN')
        price = data.get('price', 0)
        signal = data.get('signal', 'unknown')
        rsi = data.get('rsi', 50)
        strength = data.get('strength', 0.5)
        
        # Get AI recommendation
        ai_response = process_signal_with_ai(
            symbol=symbol,
            price=price,
            signal=signal,
            rsi=rsi,
            strength=strength
        )
        
        # Format response
        response = {
            "status": "success",
            "received_at": datetime.now().isoformat(),
            "symbol": symbol,
            "signal": signal,
            "ai_analysis": ai_response
        }
        
        # Log the processed signal
        logger.info(f"Processed signal for {symbol}: {response}")
        
        return jsonify(response), 200
    
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return jsonify({
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


# ============================================================================
# AI PROCESSING - Intelligence Layer
# ============================================================================

def process_signal_with_ai(symbol: str, price: float, signal: str, rsi: float, strength: float) -> dict:
    """
    Process trading signal with AI to generate recommendations
    
    Args:
        symbol: Trading pair (e.g., 'BTC', 'AAPL')
        price: Current price
        signal: 'buy' or 'sell'
        rsi: RSI value
        strength: Signal strength (0-1)
    
    Returns:
        Dictionary with AI recommendation
    """
    
    if MODEL_CHOICE == 'openai':
        return process_with_openai(symbol, price, signal, rsi, strength)
    elif MODEL_CHOICE == 'anthropic':
        return process_with_anthropic(symbol, price, signal, rsi, strength)
    else:
        # Fallback: rule-based decision
        return process_with_rules(symbol, price, signal, rsi, strength)


def process_with_openai(symbol: str, price: float, signal: str, rsi: float, strength: float) -> dict:
    """
    Use OpenAI GPT to analyze the trading signal
    
    Requires OPENAI_API_KEY environment variable
    """
    
    if not OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured, using rule-based analysis")
        return process_with_rules(symbol, price, signal, rsi, strength)
    
    try:
        import openai
        openai.api_key = OPENAI_API_KEY
        
        # Build prompt for AI
        prompt = f"""
You are a professional trading analyst. Analyze this trading signal and provide a recommendation.

Signal Details:
- Symbol: {symbol}
- Price: ${price}
- Initial Signal: {signal.upper()}
- RSI: {rsi:.1f}
- Signal Strength: {strength:.0%}

Based on the RSI and signal strength, provide:
1. Your recommendation (BUY/SELL/HOLD)
2. Confidence level (0-1)
3. Brief reasoning
4. Key risk factors

Format your response as JSON with keys: recommendation, confidence, reasoning, risks

Keep the response concise and actionable.
"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a trading analysis expert. Provide concise JSON responses."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=300
        )
        
        # Extract response
        ai_text = response.choices[0].message.content
        logger.info(f"OpenAI response: {ai_text}")
        
        # Parse JSON from response
        try:
            ai_result = json.loads(ai_text)
        except json.JSONDecodeError:
            # If not valid JSON, extract recommendation manually
            ai_result = {
                "recommendation": "BUY" if signal == "buy" else "SELL",
                "confidence": strength,
                "reasoning": ai_text,
                "risks": "Unable to parse full response"
            }
        
        return ai_result
    
    except Exception as e:
        logger.error(f"OpenAI API error: {str(e)}")
        return process_with_rules(symbol, price, signal, rsi, strength)


def process_with_anthropic(symbol: str, price: float, signal: str, rsi: float, strength: float) -> dict:
    """
    Use Anthropic Claude to analyze the trading signal
    
    Requires ANTHROPIC_API_KEY environment variable
    """
    
    if not ANTHROPIC_API_KEY:
        logger.warning("Anthropic API key not configured, using rule-based analysis")
        return process_with_rules(symbol, price, signal, rsi, strength)
    
    try:
        import anthropic
        
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        
        prompt = f"""
You are a professional trading analyst. Analyze this trading signal and provide a recommendation.

Signal Details:
- Symbol: {symbol}
- Price: ${price}
- Initial Signal: {signal.upper()}
- RSI: {rsi:.1f}
- Signal Strength: {strength:.0%}

Provide your analysis as JSON with these keys:
- recommendation: BUY, SELL, or HOLD
- confidence: 0 to 1
- reasoning: Brief explanation
- risks: Key risk factors

Keep it concise and actionable.
"""
        
        message = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        ai_text = message.content[0].text
        logger.info(f"Claude response: {ai_text}")
        
        try:
            ai_result = json.loads(ai_text)
        except json.JSONDecodeError:
            ai_result = {
                "recommendation": "BUY" if signal == "buy" else "SELL",
                "confidence": strength,
                "reasoning": ai_text,
                "risks": "Analysis complete"
            }
        
        return ai_result
    
    except Exception as e:
        logger.error(f"Anthropic API error: {str(e)}")
        return process_with_rules(symbol, price, signal, rsi, strength)


def process_with_rules(symbol: str, price: float, signal: str, rsi: float, strength: float) -> dict:
    """
    Rule-based analysis (fallback when AI APIs unavailable)
    
    Uses RSI, signal strength, and simple heuristics
    """
    
    recommendation = signal.upper()
    confidence = strength
    
    # Adjust based on RSI
    if signal == 'buy' and rsi > 50:
        confidence *= 0.8  # Less confident if RSI too high for buy
    elif signal == 'sell' and rsi < 50:
        confidence *= 0.8  # Less confident if RSI too low for sell
    
    # Build reasoning
    if rsi < 30:
        rsi_insight = "RSI indicates oversold conditions"
    elif rsi > 70:
        rsi_insight = "RSI indicates overbought conditions"
    else:
        rsi_insight = "RSI is in neutral range"
    
    reasoning = f"{rsi_insight}. Signal strength: {strength:.0%}. {recommendation} signal confirmed."
    
    risks = []
    if strength < 0.6:
        risks.append("Low signal strength - consider waiting for confirmation")
    if rsi < 20 or rsi > 80:
        risks.append("Extreme RSI - market may be overextended")
    
    return {
        "recommendation": recommendation,
        "confidence": min(confidence, 1.0),
        "reasoning": reasoning,
        "risks": " | ".join(risks) if risks else "Moderate risk profile"
    }


# ============================================================================
# UTILITY ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "TradingView AI Webhook",
        "timestamp": datetime.now().isoformat(),
        "ai_model": MODEL_CHOICE
    }), 200


@app.route('/config', methods=['GET'])
def get_config():
    """Get current configuration (sanitized)"""
    return jsonify({
        "model": MODEL_CHOICE,
        "webhook_configured": WEBHOOK_SECRET != "your-secret-key",
        "openai_configured": bool(OPENAI_API_KEY),
        "anthropic_configured": bool(ANTHROPIC_API_KEY)
    }), 200


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    logger.info("Starting TradingView AI Webhook Handler...")
    logger.info(f"Using AI model: {MODEL_CHOICE}")
    logger.info(f"OpenAI configured: {bool(OPENAI_API_KEY)}")
    logger.info(f"Anthropic configured: {bool(ANTHROPIC_API_KEY)}")
    
    # Run Flask development server
    # For production, use: gunicorn -w 4 -b 0.0.0.0:5000 handler.py
    app.run(debug=True, host='0.0.0.0', port=5000)
