import threading
import time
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

def run_bot():
    """Run the WhatsApp bot on port 2017"""
    try:
        from bot.webhook import app as bot_app
        logger.info("Starting WhatsApp Bot on port 2017...")
        bot_app.run(host='0.0.0.0', port=2017, debug=False)
    except Exception as e:
        logger.error(f"Error in bot application: {str(e)}")

def run_dashboard():
    """Run the dashboard on port 2042"""
    try:
        from dashboard.app import app as dashboard_app
        logger.info("Starting Dashboard on port 2042...")
        dashboard_app.run(host='0.0.0.0', port=2042, debug=False)
    except Exception as e:
        logger.error(f"Error in dashboard application: {str(e)}")

if __name__ == '__main__':
    print("=" * 50)
    print("ALUMNI BOT - STARTING SERVICES")
    print("=" * 50)
    
    # Run bot instruction setup if the file exists if the file exists
    try:
        from bot.fix_instruction import setup_instructions
        setup_instructions()
    except Exception as e:
        logger.error(f"Error setting up instructions: {str(e)}")
    
    # Start both services in separate threads
    bot_thread = threading.Thread(target=run_bot)
    dashboard_thread = threading.Thread(target=run_dashboard)
    
    bot_thread.daemon = True
    dashboard_thread.daemon = True
    
    dashboard_thread.start()
    time.sleep(2)  # Give dashboard time to initialize
    bot_thread.start()
    
    print("\n✅ Both services are now running!")
    print("- Dashboard: http://0.0.0.0:2042")
    print("  - Username: admin")
    print("  - Password: admin")
    print("- WhatsApp Bot: Active on webhook endpoint (port 2017)")
    print("\nPress Ctrl+C to stop both services\n")
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down services...")