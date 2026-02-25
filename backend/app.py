from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import bcrypt
import sqlite3
import datetime
import os

# 初始化Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'hospital-secret-key-2026')
CORS(app)  # 解决跨域问题

# 初始化数据库
def init_db():
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()
    
    # 用户表
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  role TEXT DEFAULT 'admin',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # 患者表
    c.execute('''CREATE TABLE IF NOT EXISTS patients
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  age INTEGER,
                  gender TEXT,
                  phone TEXT,
                  address TEXT,
                  medical_record TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # 预约表
    c.execute('''CREATE TABLE IF NOT EXISTS appointments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  patient_id INTEGER,
                  doctor_name TEXT,
                  appointment_date TEXT,
                  department TEXT,
                  status TEXT DEFAULT 'pending',
                  notes TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (patient_id) REFERENCES patients(id))''')
    
    # 用户设置表
    c.execute('''CREATE TABLE IF NOT EXISTS user_settings
                 (user_id INTEGER PRIMARY KEY,
                  dark_mode BOOLEAN DEFAULT 0,
                  font_size INTEGER DEFAULT 14,
                  primary_color TEXT DEFAULT '#3b82f6',
                  email_notifications BOOLEAN DEFAULT 1,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    # 创建默认管理员账户（admin/admin123）
    hashed_pw = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                  ('admin', 'admin@hospital.com', hashed_pw))
    except sqlite3.IntegrityError:
        pass  # 已存在则跳过
    
    conn.commit()
    conn.close()

# 初始化数据库
init_db()

# 辅助函数：数据库连接
def get_db_connection():
    conn = sqlite3.connect('hospital.db')
    conn.row_factory = sqlite3.Row  # 支持按列名访问
    return conn

# ==================== 认证接口 ====================
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
    
    # 生成JWT令牌
    token = jwt.encode({
        'user_id': user['id'],
        'username': user['username'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'role': user['role']
        }
    })

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # 密码加密
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, hashed_pw)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'User registered successfully'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Username or email already exists'}), 400

# ==================== 患者管理接口 ====================
@app.route('/api/patients', methods=['GET'])
def get_patients():
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    conn.close()
    
    return jsonify({
        'success': True,
        'patients': [dict(patient) for patient in patients]
    })

@app.route('/api/patients', methods=['POST'])
def add_patient():
    data = request.get_json()
    
    conn = get_db_connection()
    conn.execute(
        '''INSERT INTO patients (name, age, gender, phone, address, medical_record)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (data['name'], data['age'], data['gender'], data['phone'], data['address'], data.get('medical_record', ''))
    )
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Patient added successfully'}), 201

@app.route('/api/patients/<int:id>', methods=['PUT'])
def update_patient(id):
    data = request.get_json()
    
    conn = get_db_connection()
    conn.execute(
        '''UPDATE patients SET name=?, age=?, gender=?, phone=?, address=?, medical_record=?
           WHERE id=?''',
        (data['name'], data['age'], data['gender'], data['phone'], data['address'], data.get('medical_record', ''), id)
    )
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Patient updated successfully'})

@app.route('/api/patients/<int:id>', methods=['DELETE'])
def delete_patient(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM patients WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Patient deleted successfully'})

# ==================== 预约管理接口 ====================
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    conn = get_db_connection()
    appointments = conn.execute('''
        SELECT a.*, p.name as patient_name 
        FROM appointments a 
        LEFT JOIN patients p ON a.patient_id = p.id
    ''').fetchall()
    conn.close()
    
    return jsonify({
        'success': True,
        'appointments': [dict(app) for app in appointments]
    })

@app.route('/api/appointments', methods=['POST'])
def add_appointment():
    data = request.get_json()
    
    conn = get_db_connection()
    conn.execute(
        '''INSERT INTO appointments (patient_id, doctor_name, appointment_date, department, status, notes)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (data['patient_id'], data['doctor_name'], data['appointment_date'], 
         data['department'], data.get('status', 'pending'), data.get('notes', ''))
    )
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Appointment added successfully'}), 201

# ==================== 设置接口 ====================
@app.route('/api/settings/<int:user_id>', methods=['GET'])
def get_settings(user_id):
    conn = get_db_connection()
    settings = conn.execute('SELECT * FROM user_settings WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()
    
    if settings:
        return jsonify({'success': True, 'settings': dict(settings)})
    else:
        # 返回默认设置
        return jsonify({
            'success': True,
            'settings': {
                'user_id': user_id,
                'dark_mode': 0,
                'font_size': 14,
                'primary_color': '#3b82f6',
                'email_notifications': 1
            }
        })

@app.route('/api/settings/<int:user_id>', methods=['POST'])
def save_settings(user_id):
    data = request.get_json()
    
    conn = get_db_connection()
    # 先检查是否存在
    existing = conn.execute('SELECT * FROM user_settings WHERE user_id = ?', (user_id,)).fetchone()
    
    if existing:
        conn.execute(
            '''UPDATE user_settings SET dark_mode=?, font_size=?, primary_color=?, email_notifications=?
               WHERE user_id=?''',
            (data.get('dark_mode', 0), data.get('font_size', 14), 
             data.get('primary_color', '#3b82f6'), data.get('email_notifications', 1), user_id)
        )
    else:
        conn.execute(
            '''INSERT INTO user_settings (user_id, dark_mode, font_size, primary_color, email_notifications)
               VALUES (?, ?, ?, ?, ?)''',
            (user_id, data.get('dark_mode', 0), data.get('font_size', 14), 
             data.get('primary_color', '#3b82f6'), data.get('email_notifications', 1))
        )
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Settings saved successfully'})

# 启动服务器
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)