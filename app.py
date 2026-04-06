from flask import Flask, request, jsonify, render_template, session, redirect, url_for, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
import uuid
import hashlib

app = Flask(__name__, template_folder='templates')
app.secret_key = 'sincet_complaint_portal_secret_key_2025_vishva'
CORS(app)

# File paths
COMPLAINTS_FILE = 'complaints.json'
USERS_FILE = 'users.json'
DEPARTMENTS_FILE = 'departments.json'

# Password hashing function
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Pre-hashed passwords for default users
ADMIN_HASH = hash_password("admin123")
STUDENT_HASH = hash_password("student123")

# Initialize data files
def init_files():
    # Create complaints file
    if not os.path.exists(COMPLAINTS_FILE):
        with open(COMPLAINTS_FILE, 'w') as f:
            json.dump([], f)
    
    # Create users file with default users (with pre-hashed passwords)
    if not os.path.exists(USERS_FILE):
        default_users = [
            {
                "id": "admin001",
                "username": "admin",
                "password": ADMIN_HASH,  # Pre-hashed password
                "email": "admin@sincet.ac.in",
                "full_name": "System Administrator",
                "department": "Administration",
                "role": "admin",
                "created_at": datetime.now().isoformat(),
                "phone": "+91 7373765117"
            },
            {
                "id": "student001",
                "username": "student",
                "password": STUDENT_HASH,  # Pre-hashed password
                "email": "student@sincet.ac.in",
                "full_name": "Test Student",
                "department": "CSE",
                "role": "student",
                "created_at": datetime.now().isoformat(),
                "phone": "+91 9876543210"
            }
        ]
        with open(USERS_FILE, 'w') as f:
            json.dump(default_users, f, indent=4)
        print("✓ Created users.json with default users")
        print(f"  Admin: username='admin', password='admin123' (hashed: {ADMIN_HASH[:20]}...)")
        print(f"  Student: username='student', password='student123' (hashed: {STUDENT_HASH[:20]}...)")
    
    # Create departments file
    if not os.path.exists(DEPARTMENTS_FILE):
        departments = [
            "Computer Science and Engineering (CSE)",
            "Electronics and Communication Engineering (ECE)",
            "Electrical and Electronics Engineering (EEE)",
            "Mechanical Engineering (ME)",
            "Civil Engineering (CE)",
            "Information Technology (IT)",
            "Artificial Intelligence and Data Science (AIDS)",
            "Computer Science and Business Systems (CSBS)",
            "Administration",
            "Library",
            "Hostel",
            "Cafeteria",
            "Sports",
            "Transport",
            "Medical"
        ]
        with open(DEPARTMENTS_FILE, 'w') as f:
            json.dump(departments, f, indent=4)
        print("✓ Created departments.json")

# Helper functions
def load_json(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

# Load data functions
def load_complaints():
    return load_json(COMPLAINTS_FILE)

def save_complaints(complaints):
    save_json(COMPLAINTS_FILE, complaints)

def load_users():
    return load_json(USERS_FILE)

def save_users(users):
    save_json(USERS_FILE, users)

def load_departments():
    return load_json(DEPARTMENTS_FILE)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard_page():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# Debug route to check users
@app.route('/debug/users')
def debug_users():
    users = load_users()
    debug_info = []
    for user in users:
        debug_info.append({
            'username': user['username'],
            'password_length': len(user['password']),
            'password_hash': user['password'][:20] + '...' if len(user['password']) > 20 else user['password'],
            'role': user['role']
        })
    return jsonify(debug_info)

# API Routes
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        guest_mode = data.get('guest', False)
        
        print(f"Login attempt: username='{username}', guest_mode={guest_mode}")
        
        if guest_mode:
            # Create guest session
            guest_id = f"guest_{uuid.uuid4().hex[:8]}"
            session['user_id'] = guest_id
            session['username'] = 'Guest User'
            session['role'] = 'guest'
            session['full_name'] = 'Guest User'
            
            print(f"Guest login successful: {guest_id}")
            
            return jsonify({
                'success': True,
                'message': 'Guest login successful',
                'user': {
                    'id': guest_id,
                    'username': 'Guest User',
                    'role': 'guest',
                    'full_name': 'Guest User'
                }
            })
        
        # Validate input
        if not username or not password:
            print("Missing username or password")
            return jsonify({'success': False, 'message': 'Username and password are required'}), 400
        
        users = load_users()
        print(f"Loaded {len(users)} users from database")
        
        # Hash the provided password
        hashed_input_password = hash_password(password)
        print(f"Hashed input password: {hashed_input_password[:20]}...")
        
        for user in users:
            print(f"Checking user: {user['username']} with hash: {user['password'][:20]}...")
            if user['username'] == username:
                # Direct comparison of hashes
                if user['password'] == hashed_input_password:
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['role'] = user['role']
                    session['full_name'] = user.get('full_name', '')
                    session['department'] = user.get('department', '')
                    session['email'] = user.get('email', '')
                    
                    print(f"Login successful for user: {username}")
                    
                    return jsonify({
                        'success': True,
                        'message': 'Login successful',
                        'user': {
                            'id': user['id'],
                            'username': user['username'],
                            'role': user['role'],
                            'full_name': user.get('full_name', ''),
                            'department': user.get('department', ''),
                            'email': user.get('email', '')
                        }
                    })
                else:
                    print(f"Password mismatch for user: {username}")
        
        print(f"User not found or invalid credentials: {username}")
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        full_name = data.get('full_name', '').strip()
        department = data.get('department', '').strip()
        phone = data.get('phone', '').strip()
        
        print(f"Registration attempt: username='{username}', email='{email}'")
        
        # Validation
        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        users = load_users()
        
        # Check if user exists
        for user in users:
            if user['username'] == username:
                return jsonify({'success': False, 'message': 'Username already exists'}), 400
            if user['email'] == email:
                return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Create new user with hashed password
        new_user = {
            "id": str(uuid.uuid4()),
            "username": username,
            "password": hash_password(password),
            "email": email,
            "full_name": full_name,
            "department": department,
            "phone": phone,
            "role": "student",
            "created_at": datetime.now().isoformat()
        }
        
        users.append(new_user)
        save_users(users)
        
        # Auto login after registration
        session['user_id'] = new_user['id']
        session['username'] = new_user['username']
        session['role'] = new_user['role']
        session['full_name'] = new_user['full_name']
        session['department'] = new_user['department']
        session['email'] = new_user['email']
        
        print(f"Registration successful: {username}")
        
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user': {
                'id': new_user['id'],
                'username': new_user['username'],
                'role': new_user['role'],
                'full_name': new_user['full_name'],
                'department': new_user['department'],
                'email': new_user['email']
            }
        })
    
    except Exception as e:
        print(f"Registration error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/user', methods=['GET'])
def get_user_info():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    return jsonify({
        'success': True,
        'user': {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'role': session.get('role'),
            'full_name': session.get('full_name', ''),
            'department': session.get('department', ''),
            'email': session.get('email', '')
        }
    })

@app.route('/api/departments', methods=['GET'])
def get_departments():
    departments = load_departments()
    return jsonify({'success': True, 'departments': departments})

@app.route('/api/complaints', methods=['POST'])
def create_complaint():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        data = request.json
        
        # Validation
        required_fields = ['title', 'description', 'category']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'{field} is required'}), 400
        
        complaints = load_complaints()
        
        new_complaint = {
            "id": str(uuid.uuid4()),
            "title": data.get('title'),
            "description": data.get('description'),
            "category": data.get('category'),
            "subcategory": data.get('subcategory', ''),
            "priority": data.get('priority', 'Medium'),
            "status": "Pending",
            "created_by": {
                "user_id": session['user_id'],
                "username": session['username'],
                "full_name": session.get('full_name', ''),
                "department": session.get('department', '')
            },
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "comments": [],
            "assigned_to": None,
            "assigned_to_name": None,
            "resolution_details": None,
            "resolved_at": None,
            "anonymous": data.get('anonymous', False),
            "location": data.get('location', ''),
            "urgency_level": data.get('urgency_level', 'Normal')
        }
        
        complaints.append(new_complaint)
        save_complaints(complaints)
        
        print(f"New complaint created by {session['username']}: {new_complaint['title']}")
        
        return jsonify({
            'success': True, 
            'message': 'Complaint submitted successfully',
            'complaint_id': new_complaint['id']
        })
    
    except Exception as e:
        print(f"Create complaint error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/complaints', methods=['GET'])
def get_complaints():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        complaints = load_complaints()
        role = session.get('role', 'student')
        user_id = session['user_id']
        
        if role == 'admin':
            # Admin sees all complaints
            filtered_complaints = complaints
        elif role == 'guest':
            # Guests see no complaints (can only submit)
            filtered_complaints = []
        else:
            # Users see only their complaints
            filtered_complaints = [
                c for c in complaints 
                if c['created_by']['user_id'] == user_id
            ]
        
        # Sort by date (newest first)
        filtered_complaints.sort(key=lambda x: x['created_at'], reverse=True)
        
        return jsonify({'success': True, 'complaints': filtered_complaints})
    
    except Exception as e:
        print(f"Get complaints error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/complaints/<complaint_id>', methods=['GET'])
def get_complaint(complaint_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        complaints = load_complaints()
        role = session.get('role', 'student')
        user_id = session['user_id']
        
        for complaint in complaints:
            if complaint['id'] == complaint_id:
                # Check permissions
                if role == 'admin' or complaint['created_by']['user_id'] == user_id:
                    return jsonify({'success': True, 'complaint': complaint})
        
        return jsonify({'success': False, 'message': 'Complaint not found or unauthorized'}), 404
    
    except Exception as e:
        print(f"Get single complaint error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/complaints/<complaint_id>', methods=['PUT'])
def update_complaint(complaint_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        data = request.json
        complaints = load_complaints()
        role = session.get('role', 'student')
        user_id = session['user_id']
        
        for i, complaint in enumerate(complaints):
            if complaint['id'] == complaint_id:
                # Check permissions
                if role != 'admin' and complaint['created_by']['user_id'] != user_id:
                    return jsonify({'success': False, 'message': 'Unauthorized'}), 403
                
                # Update fields based on role
                if role == 'admin':
                    if 'status' in data:
                        complaint['status'] = data['status']
                        if data['status'] == 'Resolved':
                            complaint['resolved_at'] = datetime.now().isoformat()
                    
                    if 'assigned_to' in data:
                        complaint['assigned_to'] = data['assigned_to']
                        complaint['assigned_to_name'] = data.get('assigned_to_name')
                    
                    if 'resolution_details' in data:
                        complaint['resolution_details'] = data['resolution_details']
                
                # Add comment if provided
                if 'comment' in data and data['comment']:
                    comment = {
                        "id": str(uuid.uuid4()),
                        "user_id": user_id,
                        "username": session['username'],
                        "full_name": session.get('full_name', ''),
                        "text": data['comment'],
                        "created_at": datetime.now().isoformat(),
                        "role": role
                    }
                    complaint['comments'].append(comment)
                
                complaint['updated_at'] = datetime.now().isoformat()
                complaints[i] = complaint
                save_complaints(complaints)
                
                print(f"Complaint {complaint_id} updated by {session['username']}")
                
                return jsonify({'success': True, 'message': 'Complaint updated successfully'})
        
        return jsonify({'success': False, 'message': 'Complaint not found'}), 404
    
    except Exception as e:
        print(f"Update complaint error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/complaints/<complaint_id>/comments', methods=['POST'])
def add_comment(complaint_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        data = request.json
        comment_text = data.get('comment', '').strip()
        
        if not comment_text:
            return jsonify({'success': False, 'message': 'Comment cannot be empty'}), 400
        
        complaints = load_complaints()
        
        for i, complaint in enumerate(complaints):
            if complaint['id'] == complaint_id:
                comment = {
                    "id": str(uuid.uuid4()),
                    "user_id": session['user_id'],
                    "username": session['username'],
                    "full_name": session.get('full_name', ''),
                    "text": comment_text,
                    "created_at": datetime.now().isoformat(),
                    "role": session.get('role', 'user')
                }
                
                complaint['comments'].append(comment)
                complaint['updated_at'] = datetime.now().isoformat()
                
                complaints[i] = complaint
                save_complaints(complaints)
                
                print(f"Comment added to complaint {complaint_id} by {session['username']}")
                
                return jsonify({'success': True, 'message': 'Comment added successfully', 'comment': comment})
        
        return jsonify({'success': False, 'message': 'Complaint not found'}), 404
    
    except Exception as e:
        print(f"Add comment error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        complaints = load_complaints()
        role = session.get('role', 'student')
        user_id = session['user_id']
        
        if role == 'admin':
            # Admin sees all stats
            total = len(complaints)
            pending = len([c for c in complaints if c['status'] == 'Pending'])
            in_progress = len([c for c in complaints if c['status'] == 'In Progress'])
            resolved = len([c for c in complaints if c['status'] == 'Resolved'])
            cancelled = len([c for c in complaints if c['status'] == 'Cancelled'])
            
            # Category distribution
            categories = {}
            for c in complaints:
                cat = c['category']
                categories[cat] = categories.get(cat, 0) + 1
            
            # Recent complaints (last 7 days)
            week_ago = datetime.fromisoformat(datetime.now().isoformat()).timestamp() - 7 * 24 * 3600
            recent = len([c for c in complaints 
                         if datetime.fromisoformat(c['created_at']).timestamp() > week_ago])
        else:
            # Users see only their stats
            user_complaints = [
                c for c in complaints 
                if c['created_by']['user_id'] == user_id
            ]
            total = len(user_complaints)
            pending = len([c for c in user_complaints if c['status'] == 'Pending'])
            in_progress = len([c for c in user_complaints if c['status'] == 'In Progress'])
            resolved = len([c for c in user_complaints if c['status'] == 'Resolved'])
            cancelled = len([c for c in user_complaints if c['status'] == 'Cancelled'])
            categories = {}
            recent = 0
        
        return jsonify({
            'success': True,
            'stats': {
                'total': total,
                'pending': pending,
                'in_progress': in_progress,
                'resolved': resolved,
                'cancelled': cancelled,
                'categories': categories,
                'recent': recent
            }
        })
    
    except Exception as e:
        print(f"Get stats error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        complaints = load_complaints()
        users = load_users()
        
        # Calculate various statistics
        total_complaints = len(complaints)
        total_users = len([u for u in users if u['role'] == 'student'])
        
        # Status distribution
        status_dist = {}
        for c in complaints:
            status = c['status']
            status_dist[status] = status_dist.get(status, 0) + 1
        
        # Category distribution
        category_dist = {}
        for c in complaints:
            cat = c['category']
            category_dist[cat] = category_dist.get(cat, 0) + 1
        
        # Monthly trend (last 6 months)
        monthly_trend = {}
        for c in complaints:
            date = datetime.fromisoformat(c['created_at'])
            month_key = date.strftime('%Y-%m')
            
            if month_key not in monthly_trend:
                monthly_trend[month_key] = 0
            monthly_trend[month_key] += 1
        
        # Sort months and get last 6
        sorted_months = sorted(monthly_trend.keys(), reverse=True)[:6]
        monthly_data = {m: monthly_trend[m] for m in sorted_months}
        
        # Average resolution time
        resolution_times = []
        for c in complaints:
            if c['status'] == 'Resolved' and c.get('resolved_at'):
                created = datetime.fromisoformat(c['created_at'])
                resolved = datetime.fromisoformat(c['resolved_at'])
                days = (resolved - created).days
                resolution_times.append(days)
        
        avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        return jsonify({
            'success': True,
            'admin_stats': {
                'total_complaints': total_complaints,
                'total_users': total_users,
                'status_distribution': status_dist,
                'category_distribution': category_dist,
                'monthly_trend': monthly_data,
                'average_resolution_time': round(avg_resolution_time, 1),
                'pending_complaints': status_dist.get('Pending', 0),
                'high_priority': len([c for c in complaints if c['priority'] == 'High'])
            }
        })
    
    except Exception as e:
        print(f"Get admin stats error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        users = load_users()
        # Remove passwords for security
        safe_users = []
        for user in users:
            safe_user = user.copy()
            safe_user.pop('password', None)
            safe_users.append(safe_user)
        
        return jsonify({'success': True, 'users': safe_users})
    
    except Exception as e:
        print(f"Get all users error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/search/complaints', methods=['GET'])
def search_complaints():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    try:
        query = request.args.get('q', '').lower()
        category = request.args.get('category', '')
        status = request.args.get('status', '')
        date_from = request.args.get('date_from', '')
        date_to = request.args.get('date_to', '')
        
        complaints = load_complaints()
        role = session.get('role', 'student')
        user_id = session['user_id']
        
        # Filter by permissions
        if role == 'admin':
            filtered = complaints
        else:
            filtered = [c for c in complaints if c['created_by']['user_id'] == user_id]
        
        # Apply filters
        if query:
            filtered = [c for c in filtered 
                       if query in c['title'].lower() or query in c['description'].lower()]
        
        if category:
            filtered = [c for c in filtered if c['category'] == category]
        
        if status:
            filtered = [c for c in filtered if c['status'] == status]
        
        if date_from:
            date_from_obj = datetime.fromisoformat(date_from)
            filtered = [c for c in filtered 
                       if datetime.fromisoformat(c['created_at']) >= date_from_obj]
        
        if date_to:
            date_to_obj = datetime.fromisoformat(date_to)
            filtered = [c for c in filtered 
                       if datetime.fromisoformat(c['created_at']) <= date_to_obj]
        
        return jsonify({'success': True, 'complaints': filtered})
    
    except Exception as e:
        print(f"Search complaints error: {str(e)}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

# Simple test route
@app.route('/test')
def test():
    return jsonify({
        'status': 'ok',
        'message': 'Server is running',
        'users_file_exists': os.path.exists(USERS_FILE),
        'complaints_file_exists': os.path.exists(COMPLAINTS_FILE)
    })

if __name__ == '__main__':
    print("=" * 50)
    print("SINCET Complaint Portal Starting...")
    print("=" * 50)
    init_files()
    print("\n✓ Initialization complete!")
    print("\nAccess the portal at: http://localhost:5000")
    print("\nDefault Credentials:")
    print("  Admin:     username='admin', password='admin123'")
    print("  Student:   username='student', password='student123'")
    print("\nDebug endpoints:")
    print("  http://localhost:5000/debug/users - Check user data")
    print("  http://localhost:5000/test - Test server status")
    print("=" * 50)
    app.run(debug=True, port=5000)