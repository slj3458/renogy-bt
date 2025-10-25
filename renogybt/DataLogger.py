import json
import logging
import requests
import paho.mqtt.publish as publish
from configparser import ConfigParser
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

PVOUTPUT_URL = 'http://pvoutput.org/service/r2/addstatus.jsp'

class DataLogger:
    def __init__(self, config: ConfigParser):
        self.config = config

    def log_remote(self, json_data):
        headers = { "Authorization" : f"Bearer {self.config['remote_logging']['auth_header']}" }
        req = requests.post(self.config['remote_logging']['url'], json = json_data, timeout=15, headers=headers)
        logging.info("Log remote 200") if req.status_code == 200 else logging.error(f"Log remote error {req.status_code}")

    def log_mqtt(self, json_data):
        logging.info(f"mqtt logging")
        user = self.config['mqtt']['user']
        password = self.config['mqtt']['password']
        auth = None if not user or not password else {"username": user, "password": password}

        publish.single(
            self.config['mqtt']['topic'], payload=json.dumps(json_data),
            hostname=self.config['mqtt']['server'], port=self.config['mqtt'].getint('port'),
            auth=auth, client_id="renogy-bt"
        )

    def log_pvoutput(self, json_data):
        date_time = datetime.now().strftime("d=%Y%m%d&t=%H:%M")
        data = f"{date_time}&v1={json_data['power_generation_today']}&v2={json_data['pv_power']}&v3={json_data['power_consumption_today']}&v4={json_data['load_power']}&v5={json_data['controller_temperature']}&v6={json_data['battery_voltage']}"
        response = requests.post(PVOUTPUT_URL, data=data, headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Pvoutput-Apikey": self.config['pvoutput']['api_key'],
            "X-Pvoutput-SystemId":  self.config['pvoutput']['system_id']
        })
        print(f"pvoutput {response}")

    def log_email(self, json_data):
        """Send solar data via email"""
        try:
            smtp_server = self.config['email']['smtp_server']
            smtp_port = self.config['email'].getint('smtp_port')
            smtp_user = self.config['email']['smtp_user']
            smtp_password = self.config['email']['smtp_password']
            recipient = self.config['email']['recipient']
            subject = self.config['email']['subject']

            # Create message
            msg = MIMEMultipart()
            msg['From'] = smtp_user
            msg['To'] = recipient
            msg['Subject'] = subject + f" - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

            # Format data as HTML table
            html_body = self._format_data_as_html(json_data)
            msg.attach(MIMEText(html_body, 'html'))

            # Also attach JSON data
            json_text = json.dumps(json_data, indent=2)
            msg.attach(MIMEText(f"\n\nRaw JSON Data:\n{json_text}", 'plain'))

            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)

            logging.info(f"Email sent successfully to {recipient}")
        except Exception as e:
            logging.error(f"Failed to send email: {e}")

    def _format_data_as_html(self, json_data):
        """Format JSON data as an HTML table"""
        html = """
        <html>
        <head>
            <style>
                table { border-collapse: collapse; width: 100%; font-family: Arial, sans-serif; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #4CAF50; color: white; }
                tr:nth-child(even) { background-color: #f2f2f2; }
                h2 { color: #4CAF50; }
            </style>
        </head>
        <body>
            <h2>Renogy Solar Data Report</h2>
            <p><strong>Timestamp:</strong> {timestamp}</p>
            <table>
                <tr>
                    <th>Parameter</th>
                    <th>Value</th>
                </tr>
        """.format(timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

        # Add rows for each data field
        for key, value in json_data.items():
            formatted_key = key.replace('_', ' ').title()
            html += f"<tr><td>{formatted_key}</td><td>{value}</td></tr>\n"

        html += """
            </table>
        </body>
        </html>
        """
        return html
