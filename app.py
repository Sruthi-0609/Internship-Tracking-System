from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3
import os

app = Flask(__name__)
DB_NAME = 'internships.db'

# Premium Sandle & Rich Brown Corporate Theme
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Internship Training System</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 0; }
        body { background-color: #f7f2e8; color: #3e2723; min-height: 100vh; display: flex; flex-direction: column; }
        
        /* Navbar Layout with Rich Dark Brown Accent */
        .navbar { background: #4e342e; color: #fdfaf6; padding: 15px 30px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 4px 10px rgba(0,0,0,0.08); }
        .navbar h1 { font-size: 1.5rem; font-weight: 700; color: #fdfaf6; }
        .navbar h1 span { color: #d7ccc8; }
        .nav-links { display: flex; gap: 15px; align-items: center; }
        .btn-switch { background: rgba(255,255,255,0.12); color: #fdfaf6; border: 1px solid rgba(255,255,255,0.25); padding: 8px 16px; border-radius: 6px; text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s; }
        .btn-switch:hover { background: #fdfaf6; color: #4e342e; }
        
        .container { max-width: 1200px; margin: 30px auto; width: 100%; padding: 0 15px; flex: 1; }
        
        /* Role Selection Screen - Warm Sandle Card */
        .login-card { max-width: 500px; margin: 80px auto; background: #fffcf7; padding: 40px; border-radius: 12px; box-shadow: 0 8px 20px rgba(78,52,46,0.06); border-top: 5px solid #5d4037; text-align: center; }
        .login-card h2 { color: #3e2723; margin-bottom: 15px; font-size: 1.8rem; }
        .login-card p { color: #6d4c41; margin-bottom: 30px; font-size: 14px; }
        .role-btn-group { display: flex; flex-direction: column; gap: 15px; }
        .role-btn { display: flex; align-items: center; justify-content: center; gap: 10px; background: #fdfaf6; border: 2px solid #d7ccc8; padding: 18px; border-radius: 8px; text-decoration: none; color: #3e2723; font-weight: 700; font-size: 16px; transition: all 0.2s; }
        .role-btn:hover { border-color: #5d4037; background: #efebe9; color: #4e342e; transform: translateY(-2px); }

        /* Dashboard Common Cards */
        .card { background: #ffffff; border: 1px solid #d7ccc8; padding: 25px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.02); }
        .card-student { border-top: 4px solid #6d4c41; }
        .card-company { border-top: 4px solid #4e342e; }
        h2.view-title { margin-bottom: 25px; font-size: 1.5rem; font-weight: 600; display: flex; align-items: center; gap: 10px; }
        .t-student { color: #5d4037; }
        .t-company { color: #3e2723; }
        
        /* Forms Framework */
        form.app-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 15px; align-items: flex-end; margin-bottom: 25px; background: #fdfaf6; padding: 20px; border-radius: 8px; border: 1px solid #d7ccc8; }
        .group { display: flex; flex-direction: column; }
        label { margin-bottom: 6px; font-size: 12px; color: #6d4c41; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
        input, select { background: #ffffff; border: 1px solid #bcaaa4; border-radius: 6px; padding: 10px; color: #3e2723; font-size: 14px; }
        input:focus, select:focus { outline: none; border-color: #5d4037; box-shadow: 0 0 5px rgba(93,64,55,0.2); }
        
        button.btn-primary { background: linear-gradient(135deg, #6d4c41 0%, #4e342e 100%); color: #ffffff; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; font-weight: 700; font-size: 14px; height: 42px; transition: all 0.2s; }
        button.btn-primary:hover { transform: translateY(-1px); box-shadow: 0 4px 10px rgba(78,52,46,0.25); }
        
        /* Tables Infrastructure */
        .action-box { background: #efebe9; padding: 10px; border-radius: 6px; border: 1px solid #d7ccc8; }
        .btn-done { background: #5d4037; color: #fff; padding: 6px 12px; font-size: 12px; border-radius: 4px; border:none; cursor:pointer; font-weight:600; margin-top:5px; width: 100%; }
        .btn-done:hover { background: #4e342e; }
        
        .table-wrap { overflow-x: auto; border-radius: 6px; border: 1px solid #d7ccc8; margin-top: 15px; }
        table { width: 100%; border-collapse: collapse; text-align: left; background: #fff; }
        th, td { padding: 14px 16px; font-size: 14px; border-bottom: 1px solid #efebe9; }
        th { background: #fdfaf6; color: #3e2723; font-weight: 700; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
        
        /* Status Badges */
        .badge { padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 700; text-transform: uppercase; display: inline-block; }
        .Pending { background: #fff3e0; color: #e65100; border: 1px solid #ffe0b2; }
        .Shortlisted { background: #e8f5e9; color: #1b5e20; border: 1px solid #c8e6c9; }
        .Rejected { background: #ffebee; color: #b71c1c; border: 1px solid #ffcdd2; }
        
        .feedback { background: #f5f5f5; padding: 8px; border-radius: 4px; font-size: 13px; color: #4e342e; border-left: 3px solid #8d6e63; max-width: 250px; }
        .link { color: #6d4c41; text-decoration: none; font-weight: 600; }
        .link:hover { text-decoration: underline; color: #3e2723; }
        .btn-del { color: #c62828; text-decoration: none; font-size: 13px; font-weight: 600; }
        .btn-del:hover { text-decoration: underline; }
        .nodata { text-align: center; color: #8d6e63; padding: 30px; font-style: italic; }
    </style>
</head>
<body>

    <div class="navbar">
        <h1>🎓 Internship Training System <span>Portal</span></h1>
        <div class="nav-links">
            {% if current_view != 'login' %}
                <a href="/" class="btn-switch">🔄 Change Role / Exit</a>
            {% endif %}
        </div>
    </div>

    <div class="container">
        
        {% if current_view == 'login' %}
        <div class="login-card">
            <h2>Welcome to Internship Training System</h2>
            <p>Select your dashboard below to manage applications</p>
            <div class="role-btn-group">
                <a href="/dashboard/student" class="role-btn">👨‍🎓 Log In as Student Workspace</a>
                <a href="/dashboard/company" class="role-btn">🏢 Log In as Recruiter Console</a>
            </div>
        </div>
        {% endif %}

        {% if current_view == 'student' %}
        <div class="card card-student">
            <h2 class="view-title t-student">👨‍🎓 Student Dashboard Workspace</h2>
            <form action="/add_application" method="POST" class="app-form">
                <div class="group">
                    <label>Company Name</label>
                    <input type="text" name="company" placeholder="e.g., Walinns Innovation" required>
                </div>
                <div class="group">
                    <label>Job Profile / Role</label>
                    <input type="text" name="role" placeholder="e.g., Frontend Developer" required>
                </div>
                <div class="group">
                    <label>Selecting Months</label>
                    <select name="duration">
                        <option value="1 Month">1 Month</option>
                        <option value="2 Months">2 Months</option>
                        <option value="3 Months">3 Months</option>
                        <option value="6 Months">6 Months</option>
                    </select>
                </div>
                <div class="group">
                    <label>Resume Drive Link</label>
                    <input type="url" name="resume_url" placeholder="https://drive.google.com/..." required>
                </div>
                <button type="submit" class="btn-primary">Apply Now</button>
            </form>
            
            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Company</th>
                            <th>Role</th>
                            <th>Duration</th>
                            <th>Status</th>
                            <th>Recruiter Message / Alert</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for app in applications %}
                        <tr>
                            <td><strong>{{ app['company'] }}</strong></td>
                            <td>{{ app['role'] }}</td>
                            <td>{{ app['duration'] }}</td>
                            <td><span class="badge {{ app['status'] }}">{{ app['status'] }}</span></td>
                            <td>
                                {% if app['message'] %}
                                    <div class="feedback">💬 {{ app['message'] }}</div>
                                {% else %}
                                    <span style="color:#a1887f; font-style:italic;">Awaiting evaluation</span>
                                {% endif %}
                            </td>
                            <td><a href="/delete_application/{{ app['id'] }}" class="btn-del" onclick="return confirm('Withdraw application?')">Withdraw</a></td>
                        </tr>
                        {% else %}
                        <tr><td colspan="6" class="nodata">No application tracking sheets found.</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        {% endif %}

        {% if current_view == 'company' %}
        <div class="card card-company">
            <h2 class="view-title t-company">🏢 Company Recruitment Console</h2>
            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Target Corporate</th>
                            <th>Target Profile Details</th>
                            <th>Resume Link</th>
                            <th>Selection State</th>
                            <th>Evaluation Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for app in applications %}
                        <tr>
                            <td><strong>{{ app['company'] }}</strong></td>
                            <td><strong>{{ app['role'] }}</strong><br><span style="color:#6d4c41; font-size:12px;">Term: {{ app['duration'] }}</span></td>
                            <td><a href="{{ app['resume_url'] }}" target="_blank" class="link">📄 Open Resume Portfolio</a></td>
                            <td><span class="badge {{ app['status'] }}">{{ app['status'] }}</span></td>
                            <td>
                                <form action="/update_status/{{ app['id'] }}" method="POST" class="action-box">
                                    <select name="status" style="padding:4px; font-size:12px; width:100%; background:#fff;">
                                        <option value="Pending" {% if app['status']=='Pending' %}selected{% endif %}>Pending</option>
                                        <option value="Shortlisted" {% if app['status']=='Shortlisted' %}selected{% endif %}>Shortlisted (OK)</option>
                                        <option value="Rejected" {% if app['status']=='Rejected' %}selected{% endif %}>Rejected (Not OK)</option>
                                    </select>
                                    <input type="text" name="message" placeholder="Type instant notification..." value="{{ app['message'] or '' }}" style="padding:5px; font-size:11px; width:100%; margin-top:5px; background:#fff;">
                                    <button type="submit" class="btn-done">Save Evaluation</button>
                                </form>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="5" class="nodata">No student applications filed for your inspection yet.</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        {% endif %}

    </div>
</body>
</html>
"""

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def reset_and_init_db():
    conn = get_db()
    conn.execute('DROP TABLE IF EXISTS applications')
    conn.execute('''
        CREATE TABLE applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            duration TEXT NOT NULL,
            resume_url TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            message TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def login_screen():
    return render_template_string(HTML_TEMPLATE, current_view='login', applications=[])

@app.route('/dashboard/<role>')
def dashboard_router(role):
    if role not in ['student', 'company']:
        return redirect(url_for('login_screen'))
    
    conn = get_db()
    applications = conn.execute('SELECT * FROM applications ORDER BY id DESC').fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, current_view=role, applications=applications)

@app.route('/add_application', methods=['POST'])
def add_application():
    company = request.form.get('company', '').strip()
    role = request.form.get('role', '').strip()
    duration = request.form.get('duration', '3 Months')
    resume_url = request.form.get('resume_url', '').strip()

    if company and role and resume_url:
        conn = get_db()
        conn.execute(
            'INSERT INTO applications (company, role, duration, resume_url, status, message) VALUES (?, ?, ?, ?, ?, ?)',
            (company, role, duration, resume_url, 'Pending', '')
        )
        conn.commit()
        conn.close()
    return redirect(url_for('dashboard_router', role='student'))

@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    status = request.form.get('status', 'Pending')
    message = request.form.get('message', '').strip()

    conn = get_db()
    conn.execute('UPDATE applications SET status = ?, message = ? WHERE id = ?', (status, message, id))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard_router', role='company'))

@app.route('/delete_application/<int:id>')
def delete_application(id):
    conn = get_db()
    conn.execute('DELETE FROM applications WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard_router', role='student'))

if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        reset_and_init_db()
    else:
        try:
            conn = get_db()
            conn.execute('SELECT duration, resume_url, message FROM applications LIMIT 1')
            conn.close()
        except sqlite3.OperationalError:
            reset_and_init_db()
            
    app.run(host='127.0.0.1', port=5000, debug=True)