from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message  
import random
import string

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# SQLite Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grievances.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Mail Config Setup
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'nitin117saini@gmail.com'
app.config['MAIL_PASSWORD'] = 'APNA_16_DIGIT_APP_PASSWORD'  # <-- Yahan apna Google App Password daalo (bina spaces ke)

mail = Mail(app)
# Database Table Design
class Grievance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Pending')

# Unique Ticket ID Generator Function
def generate_ticket_id():
    return 'GBU-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

# Routes
@app.route('/')
def home():
    return render_template('index.html')
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == '1234':
            return redirect(url_for('admin_dashboard'))
        else:
            return "Invalid Credentials!"
    return render_template('login.html')

# Grievance Submit Route
@app.route('/submit-grievance', methods=['GET', 'POST'])
def submit_grievance():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        category = request.form.get('category')
        description = request.form.get('description')
        
        ticket_id = generate_ticket_id()
        
        new_grievance = Grievance(
            ticket_id=ticket_id,
            name=name,
            email=email,
            category=category,
            description=description
        )
        db.session.add(new_grievance)
        db.session.commit()
      
    # --- Send Email Notification ---
        try:
            msg = Message(
                subject=f"GBU Grievance Registered - Ticket #{ticket_id}",
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )
            msg.body = f"Hello {name},\n\nAapki grievance successfully submit ho gayi hai.\n\nTicket ID: {ticket_id}\nCategory: {category}\nStatus: Pending\n\nIs Ticket ID se aap portal par status track kar sakte hain."
            mail.send(msg)
            print("Email Sent Successfully!")
        except Exception as e:
            print("Email Error:", e)
             
        return f"<h3>Grievance Submitted Successfully!</h3><p>Your Ticket ID is: <b>{ticket_id}</b></p><a href='/'>Go Home</a>"
        
    return render_template('submit_grievance.html')
# Track Ticket Route (Updated)
@app.route('/track-ticket', methods=['GET', 'POST'])
def track_ticket():
    ticket_data = None
    if request.method == 'POST':
        ticket_id = request.form.get('ticket_id')
        if ticket_id:
            ticket_id = ticket_id.strip() # Extra space hatane ke liye
        ticket_data = Grievance.query.filter_by(ticket_id=ticket_id).first()
    return render_template('track_ticket.html', ticket=ticket_data)

# Status Update Route for Admin
@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    grievance = Grievance.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status:
        grievance.status = new_status
        db.session.commit()
        
        # Automatic Status Update Email Notification
        try:
            msg = Message(
                subject=f"Grievance Status Updated: {grievance.ticket_id}",
                sender=app.config['MAIL_USERNAME'],
                recipients=[grievance.student_email]
            )
            msg.body = f"Hello {grievance.student_name},\n\nYour grievance status has been updated to: {new_status}.\n\nThank you,\nGBU IT Cell"
            mail.send(msg)
        except Exception as e:
            print("Status Email Error:", e)

    return redirect('/admin')

# Admin Dashboard Route
@app.route('/admin')
def admin_dashboard():
    all_grievances = Grievance.query.all()
    return render_template('admin_dashboard.html', grievances=all_grievances)

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        return f"<h3>Registration Successful for {name}!</h3><br><a href='/'>Go to Home</a>"
    return render_template('register.html')
# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple Admin Login Check
        if username == 'admin' and password == '1234':
            return redirect('/admin')
        else:
            return "<h3>Invalid Credentials!</h3><a href='/login'>Try Again</a>"
            
    return render_template('login.html')
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Automatic Database File Creation
    app.run(debug=True)