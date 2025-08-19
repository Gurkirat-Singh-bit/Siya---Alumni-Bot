from flask import Flask, request, jsonify
import logging
from bot.responses import send_whatsapp_message
from dotenv import load_dotenv
import os
from gemini import query

# Load environment variables from a .env file
load_dotenv()

# Get the raw token value from environment variables
raw_token = os.getenv("VERIFY_TOKEN")
# Clean the token properly
if raw_token:
    # Remove any comments in the token
    if '#' in raw_token:
        raw_token = raw_token.split('#')[0].strip()
    # Remove any quotes (both at start and end)
    VERIFY_TOKEN = raw_token.strip().strip('"\'')
else:
    VERIFY_TOKEN = None

# Log the cleaned VERIFY_TOKEN for debugging
print(f"VERIFY_TOKEN cleaned to: '{VERIFY_TOKEN}'")

# Load other environment variables
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL")

# Configure logging for the application with better formatting
logging.basicConfig(
    level=logging.INFO,
    format='\n%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Initialize the Flask application
app = Flask(__name__)

@app.route('/')
def home():
    """Homepage route to check if the server is running."""
    return jsonify({
        "status": "online", 
        "message": "WhatsApp Bot Webhook Server is running"
    })

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    """
    Main webhook endpoint for WhatsApp:
    - GET: For webhook verification with WhatsApp Business API
    - POST: For receiving incoming messages
    """
    if request.method == 'GET':
        # Handle the verification request from WhatsApp
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        logger.info("="*80)
        logger.info("WEBHOOK VERIFICATION REQUEST")
        logger.info(f"Mode: {mode} | Token: {token}")
        logger.info(f"Expected token: {VERIFY_TOKEN}")
        logger.info(f"Token match: {token == VERIFY_TOKEN}")
        logger.info("="*80)
        
        # Verify the callback URL with the verification token
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            logger.info("✅ Webhook verified successfully")
            return challenge
        else:
            logger.warning(f"❌ Verification failed. Expected '{VERIFY_TOKEN}' but got '{token}'")
            return jsonify({"status": "error", "message": "Verification failed"}), 403

    elif request.method == 'POST':
        # Handle incoming messages
        try:
            data = request.get_json()
            logger.info("="*80)
            logger.info("INCOMING WEBHOOK DATA")
            logger.info("="*80)
            
            # Process the incoming message
            result = process_message(data)
            logger.info("="*80)
            return jsonify({"status": "success"}), 200
        except Exception as e:
            logger.error(f"❌ Error processing webhook: {str(e)}")
            return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/send', methods=['POST'])
def send_message():
    """Endpoint to manually send a message."""
    try:
        data = request.get_json()
        # Validate the request payload
        if not data or 'phone' not in data or 'message' not in data:
            return jsonify({"status": "error", "message": "Missing phone or message"}), 400
            
        phone = data['phone']
        message = data['message']
        
        # Add country code if not provided
        if not phone.startswith('91') and len(phone) == 10:
            phone = '91' + phone
            
        # Send the WhatsApp message
        result = send_whatsapp_message(phone, message)
        return jsonify({"status": "success", "result": result})
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/debug', methods=['GET'])
def debug():
    """Debug endpoint to test message processing."""
    try:
        # Create a test message payload similar to what WhatsApp would send
        test_data = {
            "entry": [{
                "id": "123456789",
                "changes": [{
                    "value": {
                        "messaging_product": "whatsapp",
                        "metadata": {
                            "display_phone_number": "1234567890",
                            "phone_number_id": "123456789012345"
                        },
                        "messages": [{
                            "from": "917015853705",  # Your number
                            "id": "wamid.123456789",
                            "timestamp": "1234567890",
                            "text": {
                                "body": "hi"
                            },
                            "type": "text"
                        }]
                    },
                    "field": "messages"
                }]
            }]
        }
        
        # Process this test data
        result = process_message(test_data)
        
        return jsonify({
            "status": "debug complete",
            "test_message": "hi",
            "process_result": result
        })
    except Exception as e:
        logger.error(f"Debug error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)})

def process_message(data):
    """Process incoming WhatsApp messages and status updates with detailed logging."""
    try:
        # Check if this is a WhatsApp notification
        if 'entry' in data and len(data['entry']) > 0:
            entry = data['entry'][0]
            
            if 'changes' in entry and len(entry['changes']) > 0:
                change = entry['changes'][0]
                
                if 'value' in change:
                    value = change['value']
                    
                    # Handle message events
                    if 'messages' in value and len(value['messages']) > 0:
                        message = value['messages'][0]
                        from_number = message.get('from', 'unknown')
                        
                        # Handle text messages
                        if message['type'] == 'text' and 'text' in message and 'body' in message['text']:
                            message_text = message['text']['body']
                            
                            logger.info("📩 MESSAGE RECEIVED")
                            logger.info(f"From: {from_number}")
                            logger.info(f"Content: {message_text}")
                            
                            # Query the Gemini service for a response
                            response = query(message_text)
                            
                            logger.info("📤 SENDING RESPONSE")
                            logger.info(f"To: {from_number}")
                            logger.info(f"Response: {response}")
                            
                            try:
                                # Send the response back to the user
                                result = send_whatsapp_message(from_number, response)
                                if 'error' in result:
                                    logger.error(f"❌ Failed to send message: {result['error']}")
                                else:
                                    logger.info("✅ Response sent successfully")
                            except Exception as e:
                                logger.error(f"❌ Error sending response: {str(e)}")
                            
                            return {"status": "response sent"}
                    
                    # Handle status updates
                    elif 'statuses' in value and len(value['statuses']) > 0:
                        status = value['statuses'][0]
                        status_type = status.get('status')
                        message_id = status.get('id')
                        recipient_id = status.get('recipient_id')
                        
                        logger.info("📊 MESSAGE STATUS UPDATE")
                        logger.info(f"Message ID: {message_id}")
                        logger.info(f"Recipient: {recipient_id}")
                        logger.info(f"Status: {status_type}")
                        
                        return {"status": f"status update received: {status_type}"}
        
        # If we get here, it wasn't a message or status update we could process
        logger.warning("⚠️ Received webhook data but couldn't identify a message or status to process")
        return {"status": "no message or status to process"}
        
    except Exception as e:
        logger.error(f"❌ Error processing message: {str(e)}")
        return {"error": str(e)}

# Update the last line where app.run is defined
if __name__ == '__main__':
    # Change port from 5000 to 2017
    app.run(host='0.0.0.0', port=2017, debug=False)