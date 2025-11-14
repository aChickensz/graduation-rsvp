# Graduation Party RSVP Application

A Flask-based web application for managing graduation party RSVPs with email notifications and password-protected admin dashboard.

## Features

- 🎓 Beautiful invitation page
- 📝 RSVP form with guest count tracking
- 📧 Automatic email confirmations to guests
- 🔒 Password-protected admin dashboard
- 📊 Real-time guest list and attendance tracking
- 🔔 Email notifications for new RSVPs and deletions
- 🗑️ Delete responses from admin panel
- 💾 SQLite database for data persistence
- 🐳 Docker support for easy deployment

## Prerequisites

- Docker and Docker Compose (recommended)
- OR Python 3.9+ and pip (for local development)

## Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd graduation-rsvp
   ```

2. **Create your `.env` file**
   ```bash
   cp .env .env
   ```
   Then edit `.env` with your actual values:
   - Set your Gmail address and app password
   - Update event details (date, time, location)
   - Set admin password for dashboard access
   - Generate a secret key (see Security section below)
   - Customize host name

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Invitation: `http://localhost:10110/`
   - RSVP form: `http://localhost:10110/rsvp`
   - Admin dashboard: `http://localhost:10110/responses` (requires password)

## Local Development Setup

1. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install flask flask-mail python-dotenv
   ```

3. **Create and configure `.env` file**
   ```bash
   cp .env .env
   ```
   Edit with your settings.

4. **Run the application**
   ```bash
   python app.py
   ```

## Gmail Setup

To send emails, you need a Gmail App Password:

1. Enable 2-Factor Authentication on your Google account
2. Go to [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Generate a new app password for "Mail"
4. Use this password in your `.env` file (not your regular Gmail password)

## Security Setup

### Admin Password
Set a strong password for the admin dashboard in your `.env` file:
```bash
ADMIN_PASSWORD=your-secure-password-here
```

### Secret Key
Generate a secret key for Flask sessions. Run this Python command:
```python
python -c "import secrets; print(secrets.token_hex(32))"
```
Then add it to your `.env` file:
```bash
SECRET_KEY=your-generated-secret-key-here
```

## Environment Variables

All configuration is done through the `.env` file:

| Variable | Description | Example |
|----------|-------------|---------|
| `MAIL_SERVER` | SMTP server | `smtp.gmail.com` |
| `MAIL_PORT` | SMTP port | `587` |
| `MAIL_USE_TLS` | Use TLS encryption | `True` |
| `MAIL_USERNAME` | Your email address | `your-email@gmail.com` |
| `MAIL_PASSWORD` | Gmail app password | `xxxx xxxx xxxx xxxx` |
| `HOST_NAME` | Event host name | `Your Name` |
| `ADMIN_EMAIL` | Admin notification email | `your-email@gmail.com` |
| `ADMIN_PASSWORD` | Admin dashboard password | `SecurePassword123` |
| `SECRET_KEY` | Flask session secret key | `generated-secret-key` |
| `EMAIL_SUBJECT` | Confirmation email subject | `Grad Party Confirmation` |
| `EVENT_DATE` | Event date | `Saturday, September 13th, 2025` |
| `EVENT_TIME` | Event time | `4:00 PM` |
| `EVENT_LOCATION` | Event address | `123 Main St, City, State 12345` |
| `PORT` | Application port | `10110` |
| `DEBUG` | Debug mode | `True` or `False` |

## Project Structure

```
.
├── app.py                  # Main Flask application
├── docker-compose.yml      # Docker configuration
├── .env                    # Environment variables (create from template)
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── rsvp.db                # SQLite database (created automatically)
├── templates/             # HTML templates
│   ├── invitation.html    # Invitation page
│   ├── rsvp.html         # RSVP form
│   ├── thankyou.html     # Thank you page
│   ├── responses.html    # Admin dashboard
│   └── login.html        # Admin login page
└── static/               # Static files (CSS, images)
    ├── styles.css        # Application styles
    ├── img.png          # Main image
    ├── img2.png         # Social media preview image
    └── favicon.ico      # Site favicon
```

## Usage

### For Guests
1. Visit the invitation page
2. Click the RSVP button
3. Fill out the form with:
   - Family name
   - Attendance status (Yes/No)
   - Number of attendees
   - Optional email for confirmation
4. Receive automatic email confirmation (if email provided)

### For Admins
1. Visit `/responses`
2. Enter your admin password
3. View all RSVPs and total confirmed guests
4. Delete entries if needed
5. Click "Logout" when done
6. Receive email notifications for all submissions and deletions

## Email Notifications

The app sends two types of emails:

1. **Guest Confirmation** (optional - if guest provides email)
   - Confirms their RSVP
   - Includes event details
   - Personalized with family name

2. **Admin Notifications** (always sent)
   - New RSVP submissions with full details
   - Complete list of all current RSVPs
   - Deletion notifications

## Docker Commands

```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Remove everything including volumes (WARNING: deletes database)
docker-compose down -v
```

## Database

The application uses SQLite to store RSVPs. The database file (`rsvp.db`) is created automatically on first run.

**Database Schema:**
- `id`: Unique identifier
- `rsvp`: "Yes" or "No"
- `family_name`: Family/guest name
- `attendees`: Number of people attending
- `submitted_at`: Timestamp of submission

## Security Notes

- **Never commit `.env` file to version control** - It contains sensitive passwords
- Use Gmail App Passwords, not your regular password
- Set a strong `ADMIN_PASSWORD` for dashboard access
- Generate a random `SECRET_KEY` using the provided command
- Keep `rsvp.db` in `.gitignore` to protect guest data
- Consider changing `DEBUG=False` for production
- Use HTTPS in production for secure password transmission

## Troubleshooting

**Emails not sending:**
- Verify Gmail App Password is correct
- Check 2FA is enabled on your Google account
- Ensure `MAIL_USERNAME` and `MAIL_PASSWORD` are set correctly

**Can't access admin dashboard:**
- Verify `ADMIN_PASSWORD` is set in `.env`
- Ensure `SECRET_KEY` is set in `.env`
- Check browser console for errors

**Port already in use:**
- Change `PORT` in `.env` to an available port
- Restart Docker container: `docker-compose restart`

**Database not persisting:**
- Check that `rsvp-data` volume is created
- Verify volume mount in docker-compose.yml

**Responsive layout issues:**
- Ensure the CSS snippet for `.card` responsive width is added to `styles.css`

## Customization

### Images
Replace these files in the `static/` folder:
- `img.png` - Main graduate image shown on pages
- `img2.png` - Social media preview image
- `favicon.ico` - Browser tab icon

### Styling
Modify `static/styles.css` to customize colors, fonts, and layout

### Email Templates
Edit the email body text in `app.py` under the `/submit` route

## License

This project is open source and available for personal use.

## Support

For issues or questions, please open an issue on the GitHub reposito