# Email Setup Guide for Renogy BT

This guide explains how to read data from your Renogy BT device and send it via email.

## Quick Start

1. **Configure the device** - Edit `config_renogy_bt1.ini`:
   - Set `mac_addr` to your device's MAC address (or leave blank to auto-discover)
   - Set `alias` to match your device (e.g., "renogy-bt1" or "BT-TH-XXXXXX")
   - Set the device `type` (RNG_CTRL for charge controllers, RNG_BATT for batteries, etc.)

2. **Configure email settings** in `config_renogy_bt1.ini`:
   ```ini
   [email]
   enabled = true
   smtp_server = smtp.gmail.com
   smtp_port = 587
   smtp_user = your-email@gmail.com
   smtp_password = your-app-password
   recipient = curlyj.931@gmail.com
   subject = Renogy BT1 Solar Data Report
   ```

3. **Run the script**:
   ```bash
   python3 read_and_email.py
   ```

## Email Configuration Details

### For Gmail Users

If you're using Gmail to send emails, you'll need to:

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate an App Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Copy the 16-character password
   - Use this password in the `smtp_password` field (NOT your regular Gmail password)

### Configuration Options

- `enabled`: Set to `true` to enable email notifications
- `smtp_server`: SMTP server address (e.g., smtp.gmail.com, smtp.office365.com)
- `smtp_port`: Usually 587 for TLS or 465 for SSL
- `smtp_user`: Your email address for sending
- `smtp_password`: Your email password or app-specific password
- `recipient`: Email address to receive the reports (set to curlyj.931@gmail.com)
- `subject`: Email subject line

### Other Email Providers

#### Outlook/Office 365
```ini
smtp_server = smtp.office365.com
smtp_port = 587
```

#### Yahoo Mail
```ini
smtp_server = smtp.mail.yahoo.com
smtp_port = 587
```

#### Custom SMTP Server
```ini
smtp_server = your.smtp.server.com
smtp_port = 587  # or 465 for SSL
```

## Finding Your Device

If you don't know your device's MAC address:

1. Set `mac_addr` to blank in the config file
2. Run the script - it will list nearby BT-TH devices
3. Look for devices starting with "BT-TH-"
4. Copy the MAC address and alias to your config file

Alternatively, use a BLE scanner app like [BLE Scanner](https://play.google.com/store/apps/details?id=com.macdom.ble.blescanner) on your phone.

## Running the Script

### Single Read (One-time email)
```bash
python3 read_and_email.py
```

### With Custom Config File
```bash
python3 read_and_email.py my_custom_config.ini
```

### Scheduled Emails (Cron Job)

To receive emails automatically every hour:

```bash
crontab -e
```

Add this line:
```
0 * * * * cd /home/user/renogy-bt && python3 /home/user/renogy-bt/read_and_email.py
```

For every 30 minutes:
```
*/30 * * * * cd /home/user/renogy-bt && python3 /home/user/renogy-bt/read_and_email.py
```

## Email Format

The email will contain:
- **HTML Table**: Nicely formatted data with all readings
- **Raw JSON**: Complete data in JSON format for parsing/processing

Sample data includes:
- Battery voltage, current, percentage
- Solar panel voltage, current, power
- Controller and battery temperature
- Daily power generation and consumption
- Charging status and battery type
- And more...

## Troubleshooting

### "No module named 'renogybt'"
Install dependencies:
```bash
python3 -m pip install -r requirements.txt
```

### "Login failed" or "Authentication error"
- For Gmail: Make sure you're using an App Password, not your regular password
- Check that 2FA is enabled on your Google account
- Verify smtp_user and smtp_password are correct

### "Device not found"
- Make sure your device is powered on and within Bluetooth range
- Check that the MAC address and alias are correct
- Try running without a MAC address to discover nearby devices

### "Failed to send email: [SSL: CERTIFICATE_VERIFY_FAILED]"
Your system may need updated SSL certificates. Try:
```bash
sudo apt-get update
sudo apt-get install ca-certificates
```

## Integration with Other Services

The email functionality works alongside other logging options:
- **MQTT**: Local broker logging (Home Assistant, etc.)
- **PVOutput**: Cloud solar monitoring
- **Custom Server**: HTTP POST to your own endpoint

All can be enabled simultaneously in the config file.

## Additional Scripts

- `example.py`: Original example script (now supports email too)
- `read_and_email.py`: Dedicated script for email reports with better validation

Both scripts support the same configuration file format.
