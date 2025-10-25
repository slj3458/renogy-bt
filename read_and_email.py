#!/usr/bin/env python3
"""
Read data from Renogy BT device and send via email.

Usage:
    python3 read_and_email.py [config_file]

If no config file is specified, it will use config_renogy_bt1.ini by default.
"""

import logging
import configparser
import os
import sys
from renogybt import InverterClient, RoverClient, RoverHistoryClient, BatteryClient, DataLogger, Utils

logging.basicConfig(level=logging.INFO)

# Use config_renogy_bt1.ini by default
config_file = sys.argv[1] if len(sys.argv) > 1 else 'config_renogy_bt1.ini'
config_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), config_file)

if not os.path.exists(config_path):
    logging.error(f"Config file not found: {config_path}")
    logging.error("Please create the config file or specify a different one")
    sys.exit(1)

config = configparser.ConfigParser(inline_comment_prefixes=('#'))
config.read(config_path)
data_logger: DataLogger = DataLogger(config)

# Validate email configuration
if not config.has_section('email') or not config['email'].getboolean('enabled'):
    logging.error("Email is not enabled in the config file!")
    logging.error("Please set [email] enabled = true in your config file")
    sys.exit(1)

# Check required email settings
required_email_fields = ['smtp_server', 'smtp_port', 'smtp_user', 'smtp_password', 'recipient']
for field in required_email_fields:
    if not config['email'].get(field):
        logging.error(f"Missing required email configuration: {field}")
        sys.exit(1)

# The callback function when you receive data
def on_data_received(client, data):
    filtered_data = Utils.filter_fields(data, config['data']['fields'])
    logging.info("{} => Data received with {} fields".format(client.device.alias(), len(filtered_data)))

    # Log to console
    logging.debug("Data: {}".format(filtered_data))

    # Send email
    logging.info("Sending email to {}...".format(config['email']['recipient']))
    data_logger.log_email(json_data=filtered_data)

    # Also log to other configured services if enabled
    if config['remote_logging'].getboolean('enabled'):
        data_logger.log_remote(json_data=filtered_data)
    if config['mqtt'].getboolean('enabled'):
        data_logger.log_mqtt(json_data=filtered_data)
    if config['pvoutput'].getboolean('enabled') and config['device']['type'] == 'RNG_CTRL':
        data_logger.log_pvoutput(json_data=filtered_data)

    # Disconnect after sending (single read)
    if not config['data'].getboolean('enable_polling'):
        client.disconnect()

# Start client based on device type
logging.info(f"Connecting to device: {config['device']['alias']}")
logging.info(f"Device type: {config['device']['type']}")

if config['device']['type'] == 'RNG_CTRL':
    RoverClient(config, on_data_received).connect()
elif config['device']['type'] == 'RNG_CTRL_HIST':
    RoverHistoryClient(config, on_data_received).connect()
elif config['device']['type'] == 'RNG_BATT':
    BatteryClient(config, on_data_received).connect()
elif config['device']['type'] == 'RNG_INVT':
    InverterClient(config, on_data_received).connect()
else:
    logging.error("Unknown device type: {}".format(config['device']['type']))
    sys.exit(1)
