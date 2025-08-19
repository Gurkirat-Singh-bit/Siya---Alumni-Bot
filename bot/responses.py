import logging
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def send_whatsapp_message(to_number, message_text):
    """Send a WhatsApp message using the Cloud API."""
    try:
        headers = {
            'Authorization': f'Bearer {ACCESS_TOKEN}',
            'Content-Type': 'application/json'
        }
        
        url = WHATSAPP_API_URL
        
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to_number,
            "type": "text",
            "text": {
                "body": message_text
            }
        }
        
        logger.info(f"Sending message to WhatsApp API: {url}")
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            logger.info(f"Message sent successfully to {to_number}")
            return response.json()
        else:
            error_message = f"{response.status_code} {response.reason} for url: {url}"
            logger.error(error_message)
            return {"error": error_message, "details": response.text}
            
    except Exception as e:
        error_message = str(e)
        logger.error(f"Failed to send message: {error_message}")
        return {"error": error_message}
