import os
import sys
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Make sure bot instructions directory exists
os.makedirs('bot/instructions', exist_ok=True)

# Run bot instruction setup
try:
    from bot.fix_instruction import setup_instructions
    setup_instructions()
except Exception as e:
    logger.error(f"Error setting up instructions: {str(e)}")

# Import Flask applications
try:
    from bot.webhook import app as bot_application
    from dashboard.app import app as dashboard_application
except Exception as e:
    logger.error(f"Error importing Flask applications: {str(e)}")