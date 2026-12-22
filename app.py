
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'foodbridge-secret-key-change-later'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///foodbridge.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200), nullable=False)
    deadline = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(30), default='Available')
    donor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    donor = db.relationship('User', backref='donations')


class DonationRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    donation_id = db.Column(
        db.Integer,
        db.ForeignKey('donation.id'),
        nullable=False
    )

    recipient_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default='Pending'
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    donation = db.relationship(
        'Donation',
        backref='requests'
    )

    recipient = db.relationship(
        'User',
        backref='food_requests'
    )


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        role = request.form['role']

        if not name or not email or not password:
            flash('Please fill in all fields.')
            return redirect(url_for('register'))

        if len(password) < 8:
            flash('Password must contain at least 8 characters.')
            return redirect(url_for('register'))

        if role not in ['donor', 'recipient']:
            flash('Please select a valid account type.')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.')
            return redirect(url_for('register'))

        user = User(name=name, email=email, role=role)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))

        flash('Invalid email or password.')

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'donor':
        return redirect(url_for('donor_dashboard'))
    return redirect(url_for('recipient_dashboard'))


@app.route('/donor-dashboard')
@login_required
def donor_dashboard():
    if current_user.role != 'donor':
        flash('Access denied.')
        return redirect(url_for('dashboard'))

    donations = Donation.query.filter_by(
        donor_id=current_user.id
    ).order_by(Donation.created_at.desc()).all()

    return render_template('donor_dashboard.html', donations=donations)


@app.route('/add-donation', methods=['GET', 'POST'])
@login_required
def add_donation():
    if current_user.role != 'donor':
        flash('Only donors can add donations.')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        donation = Donation(
            food_name=request.form['food_name'].strip(),
            category=request.form['category'],
            quantity=request.form['quantity'].strip(),
            description=request.form['description'].strip(),
            location=request.form['location'].strip(),
            deadline=request.form['deadline'],
            donor_id=current_user.id
        )

        db.session.add(donation)
        db.session.commit()

        flash('Your food donation has been added successfully!')
        return redirect(url_for('donor_dashboard'))

    return render_template('add_donation.html')



@app.route('/recipient-dashboard')
@login_required
def recipient_dashboard():

    if current_user.role != 'recipient':
        flash('Access denied.')
        return redirect(url_for('dashboard'))

    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    location = request.args.get('location', '').strip()

    query = Donation.query.filter_by(status='Available')

    if search:
        query = query.filter(
            Donation.food_name.ilike(f'%{search}%')
        )

    if category:
        query = query.filter(
            Donation.category == category
        )

    if location:
        query = query.filter(
            Donation.pickup_location.ilike(f'%{location}%')
        )

    donations = query.order_by(
        Donation.created_at.desc()
    ).all()

    return render_template(
        'recipient_dashboard.html',
        donations=donations,
        search=search,
        category=category,
        location=location
    )



@app.route('/request-donation/<int:donation_id>', methods=['POST'])
@login_required
def request_donation(donation_id):

    if current_user.role != 'recipient':
        flash('Only recipients can request food.')
        return redirect(url_for('dashboard'))

    donation = db.session.get(Donation, donation_id)

    if not donation or donation.status != 'Available':
        flash('This donation is no longer available.')
        return redirect(url_for('recipient_dashboard'))

    if donation.donor_id == current_user.id:
        flash('You cannot request your own donation.')
        return redirect(url_for('recipient_dashboard'))

    existing = DonationRequest.query.filter_by(
        donation_id=donation_id,
        recipient_id=current_user.id
    ).first()

    if existing:
        flash('You have already requested this donation.')
        return redirect(url_for('recipient_dashboard'))

    food_request = DonationRequest(
        donation_id=donation_id,
        recipient_id=current_user.id
    )

    db.session.add(food_request)
    db.session.commit()

    flash('Food request submitted successfully!')
    return redirect(url_for('recipient_dashboard'))


@app.route('/donation-requests')
@login_required
def donation_requests():

    if current_user.role != 'donor':
        flash('Access denied.')
        return redirect(url_for('dashboard'))

    requests = DonationRequest.query.join(Donation).filter(
        Donation.donor_id == current_user.id
    ).order_by(DonationRequest.created_at.desc()).all()

    return render_template(
        'donation_requests.html',
        requests=requests
    )


@app.route('/handle-request/<int:request_id>/<action>', methods=['POST'])
@login_required
def handle_request(request_id, action):

    if current_user.role != 'donor':
        flash('Access denied.')
        return redirect(url_for('dashboard'))

    food_request = db.session.get(DonationRequest, request_id)

    if not food_request or food_request.donation.donor_id != current_user.id:
        flash('Request not found.')
        return redirect(url_for('donation_requests'))

    if action not in ['approve', 'reject']:
        flash('Invalid action.')
        return redirect(url_for('donation_requests'))

    if food_request.status != 'Pending':
        flash('This request has already been processed.')
        return redirect(url_for('donation_requests'))

    donation = food_request.donation

    if action == 'approve':
        if donation.status != 'Available':
            flash('This donation is no longer available.')
            return redirect(url_for('donation_requests'))

        food_request.status = 'Approved'
        donation.status = 'Reserved'

        other_requests = DonationRequest.query.filter(
            DonationRequest.donation_id == donation.id,
            DonationRequest.id != food_request.id,
            DonationRequest.status == 'Pending'
        ).all()

        for other in other_requests:
            other.status = 'Rejected'

        flash('Food request approved successfully!')

    else:
        food_request.status = 'Rejected'
        flash('Food request rejected.')

    db.session.commit()

    return redirect(url_for('donation_requests'))


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('home'))


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)
