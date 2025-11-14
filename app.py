from flask import Flask, render_template, request, redirect, session
import sqlite3
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Set secret key for sessions (required for password protection)
app.secret_key = os.getenv('SECRET_KEY', 'default-secret-key-change-this')

# Make environment variables available in templates
@app.context_processor
def inject_config():
    return {
        'config': {
            'HOST_NAME': os.getenv('HOST_NAME'),
            'EVENT_DATE': os.getenv('EVENT_DATE'),
            'EVENT_TIME': os.getenv('EVENT_TIME'),
            'EVENT_LOCATION': os.getenv('EVENT_LOCATION')
        }
    }

# Email configuration from environment variables
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

mail = Mail(app)

def init_db():
    with sqlite3.connect("rsvp.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rsvp (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rsvp TEXT,
                family_name TEXT,
                attendees INTEGER,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

@app.route('/')
def invitation():
    return render_template('invitation.html')



@app.route('/rsvp')
def rsvp_form():
    return render_template('rsvp.html')

@app.route('/responses', methods=['GET', 'POST'])
def responses():
    # Check if password is submitted
    if request.method == 'POST':
        password = request.form.get('password')
        if password == os.getenv('ADMIN_PASSWORD'):
            # Store authentication in session
            session['authenticated'] = True
            return redirect('/responses')
        else:
            return render_template('login.html', error=True)
    
    # Check if already authenticated
    if not session.get('authenticated'):
        return render_template('login.html', error=False)
    
    with sqlite3.connect("rsvp.db") as conn:
        rows = conn.execute("SELECT * FROM rsvp ORDER BY submitted_at DESC").fetchall()
        total = conn.execute("SELECT SUM(attendees) FROM rsvp WHERE rsvp = 'Yes'").fetchone()[0] or 0
    
    return render_template('responses.html', 
                         responses=rows,
                         total_attendees=total)

@app.route('/logout')
def logout():
    session.pop('authenticated', None)
    return redirect('/')

@app.route('/submit', methods=['POST'])
def submit():
    rsvp = request.form['rsvp']
    family_name = request.form['family_name']
    attendees = request.form['attendees']
    email = request.form.get('email')

    with sqlite3.connect("rsvp.db") as conn:
        conn.execute("INSERT INTO rsvp (rsvp, family_name, attendees) VALUES (?, ?, ?)",
                     (rsvp, family_name, attendees))
        
        # Get all responses for the admin email
        all_responses = conn.execute("SELECT * FROM rsvp").fetchall()
        total_yes = conn.execute("SELECT SUM(attendees) FROM rsvp WHERE rsvp = 'Yes'").fetchone()[0] or 0

    # Send confirmation email to guest if they provided one
    if email:
        msg = Message(os.getenv('EMAIL_SUBJECT'),
                      sender=f"{os.getenv('HOST_NAME')} <{os.getenv('MAIL_USERNAME')}>",
                      recipients=[email])
        msg.body = f"""Hi {family_name} Family,

Thank you for your RSVP to my graduation party!

Here are the details of the event:

🎓 Date: {os.getenv('EVENT_DATE')}
⏰ Time: {os.getenv('EVENT_TIME')}
📍 Location: {os.getenv('EVENT_LOCATION')}

I'm excited to celebrate this special milestone with you!

If you have any questions or need to update your RSVP, just shoot me a message!

Best,  
{os.getenv('HOST_NAME')}
"""
        mail.send(msg)

    # Send notification email to admin
    admin_msg = Message("New RSVP Submission",
                       sender=f"{os.getenv('HOST_NAME')} <{os.getenv('MAIL_USERNAME')}>",
                       recipients=[os.getenv('ADMIN_EMAIL')])
    
    # Format all responses for the email
    responses_text = "\n\nAll RSVPs:\n"
    responses_text += "-" * 50 + "\n"
    for response in all_responses:
        responses_text += f"Family: {response[2]}\n"
        responses_text += f"Attending: {response[1]}\n"
        responses_text += f"Number of Guests: {response[3]}\n"
        responses_text += "-" * 50 + "\n"
    
    responses_text += f"\nTotal Confirmed Guests: {total_yes}"

    admin_msg.body = f"""New RSVP Submission Received:

Family Name: {family_name}
Attending: {rsvp}
Number of Guests: {attendees}
Contact Email: {email if email else 'Not provided'}

{responses_text}
"""
    mail.send(admin_msg)

    return render_template('thankyou.html', 
                         family_name=family_name,
                         rsvp=rsvp,
                         attendees=attendees)

@app.route('/delete/<int:response_id>', methods=['POST'])
def delete_response(response_id):
    with sqlite3.connect("rsvp.db") as conn:
        # Get the response details before deleting
        response = conn.execute("SELECT * FROM rsvp WHERE id = ?", (response_id,)).fetchone()
        if response:
            # Delete the response
            conn.execute("DELETE FROM rsvp WHERE id = ?", (response_id,))
            
            # Send notification email to admin about the deletion
            admin_msg = Message("RSVP Deleted",
                              sender=f"{os.getenv('HOST_NAME')} <{os.getenv('MAIL_USERNAME')}>",
                              recipients=[os.getenv('ADMIN_EMAIL')])
            
            admin_msg.body = f"""An RSVP has been deleted:

Family Name: {response[2]}
Attending: {response[1]}
Number of Guests: {response[3]}

The response has been removed from the database.
"""
            mail.send(admin_msg)
    
    return redirect('/responses')

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 10110)), debug=os.getenv('DEBUG', 'True').lower() == 'true')