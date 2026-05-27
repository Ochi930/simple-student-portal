from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# File to store user data
USER_DATA_FILE = 'users.json'

# Load users from file
def load_users():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r') as f:
            return json.load(f)
    return []

# Save users to file
def save_users(users):
    with open(USER_DATA_FILE, 'w') as f:
        json.dump(users, f, indent=2)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    full_name = data.get('fullName')
    email = data.get('email')
    reg_number = data.get('regNumber')
    course = data.get('course')
    password = data.get('password')
    
    # Validation
    if not all([full_name, email, reg_number, course, password]):
        return jsonify({'message': 'All fields are required!'}), 400
    
    if len(password) < 6:
        return jsonify({'message': 'Password must be at least 6 characters!'}), 400
    
    users = load_users()
    
    # Check if user already exists
    for user in users:
        if user['regNumber'] == reg_number:
            return jsonify({'message': 'Registration number already exists!'}), 400
        if user['email'] == email:
            return jsonify({'message': 'Email already registered!'}), 400
    
    # Create new user
    new_user = {
        'fullName': full_name,
        'email': email,
        'regNumber': reg_number,
        'course': course,
        'password': password  # In production, hash this!
    }
    
    users.append(new_user)
    save_users(users)
    
    return jsonify({'message': 'Registration successful!'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    reg_number = data.get('regNumber')
    password = data.get('password')
    
    if not reg_number or not password:
        return jsonify({'message': 'Registration number and password required!'}), 400
    
    users = load_users()
    
    for user in users:
        if user['regNumber'] == reg_number and user['password'] == password:
            return jsonify({
                'message': 'Login successful!',
                'name': user['fullName'],
                'regNumber': user['regNumber'],
                'course': user['course']
            }), 200
    
    return jsonify({'message': 'Invalid registration number or password!'}), 401

@app.route('/api/users', methods=['GET'])
def get_users():
    users = load_users()
    # Remove passwords for security
    for user in users:
        user.pop('password', None)
    return jsonify(users), 200

if __name__ == '__main__':
    # Create sample user file if it doesn't exist
    if not os.path.exists(USER_DATA_FILE):
        sample_users = [
            {
                'fullName': 'John Adewale Okafor',
                'email': 'john@university.edu',
                'regNumber': '2023CS0001',
                'course': 'BSc Computer Science',
                'password': 'password123'
            }
        ]
        save_users(sample_users)
    
    app.run(debug=True, port=5000)