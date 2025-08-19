import multiprocessing
import os

# Create logs directory if it doesn't exist
os.makedirs('logs', exist_ok=True)

# Basic settings
bind = "0.0.0.0:2042"  # For dashboard app
workers = multiprocessing.cpu_count() + 1
threads = 2
worker_class = "gevent"
timeout = 120
keepalive = 5

# Logging
loglevel = "info"
accesslog = "logs/gunicorn_dashboard_access.log"
errorlog = "logs/gunicorn_dashboard_error.log"
capture_output = True

# Process naming
proc_name = "alumni_dashboard"

# Security and limits
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190