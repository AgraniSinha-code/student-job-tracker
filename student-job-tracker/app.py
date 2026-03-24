from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# CREATE DB
def init_db():
    conn = sqlite3.connect('jobs.db')
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            role TEXT,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# HOME → redirect to dashboard
@app.route('/')
def home():
    return redirect('/dashboard')

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('jobs.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()

    applied = len([j for j in jobs if j[3] == "Applied"])
    interview = len([j for j in jobs if j[3] == "Interview"])
    selected = len([j for j in jobs if j[3] == "Selected"])
    rejected = len([j for j in jobs if j[3] == "Rejected"])

    conn.close()

    return render_template('dashboard.html',
                           jobs=jobs,
                           applied=applied,
                           interview=interview,
                           selected=selected,
                           rejected=rejected)

# ADD JOB
@app.route('/add', methods=['GET', 'POST'])
def add_job():
    if request.method == 'POST':
        company = request.form.get('company')
        role = request.form.get('role')
        status = request.form.get('status')

        conn = sqlite3.connect('jobs.db')
        cur = conn.cursor()

        cur.execute("INSERT INTO jobs (company, role, status) VALUES (?, ?, ?)",
                    (company, role, status))

        conn.commit()
        conn.close()

        return redirect('/dashboard')

    return render_template('add_job.html')

# DELETE
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('jobs.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM jobs WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

# EDIT
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_job(id):
    conn = sqlite3.connect('jobs.db')
    cur = conn.cursor()

    if request.method == 'POST':
        company = request.form.get('company')
        role = request.form.get('role')
        status = request.form.get('status')

        cur.execute("UPDATE jobs SET company=?, role=?, status=? WHERE id=?",
                    (company, role, status, id))
        conn.commit()
        conn.close()
        return redirect('/dashboard')

    cur.execute("SELECT * FROM jobs WHERE id=?", (id,))
    job = cur.fetchone()
    conn.close()

    return render_template('edit_job.html', job=job)

if __name__ == '__main__':
    app.run(debug=True)