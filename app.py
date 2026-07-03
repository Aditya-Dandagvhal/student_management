
from flask import Flask, render_template, request, redirect,session
import psycopg2

app = Flask(__name__)
app.secret_key = "secret123"
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid login"

    return render_template('login.html')
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="student_db",
        user="postgres",
        password="Aditya@123"
    )

from flask import session, redirect

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')
    return render_template('index.html')
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        roll_no = request.form['roll_no']
        course = request.form['course']
        age = request.form['age']
        email = request.form['email']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO students (name, roll_no, course, age, email) VALUES (%s,%s,%s,%s,%s)",
            (name, roll_no, course, age, email)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect('/')

    return render_template('add_student.html')

@app.route('/add_marks', methods=['GET','POST'])
def add_marks():
    if request.method == 'POST':
        student_id = request.form['student_id']
        subject = request.form['subject']
        marks = request.form['marks']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO marks (student_id, subject, marks) VALUES (%s,%s,%s)",
            (student_id, subject, marks)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect('/')

    return render_template('add_marks.html')

@app.route('/add_attendance', methods=['GET','POST'])
def add_attendance():
    if request.method == 'POST':
        student_id = request.form['student_id']
        total = request.form['total']
        attended = request.form['attended']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO attendance (student_id, total_classes, attended_classes) VALUES (%s,%s,%s)",
            (student_id, total, attended)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect('/')

    return render_template('add_attendance.html')

@app.route('/full')
def full():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT s.id, s.name, s.roll_no, s.course, s.age,
           m.subject, m.marks,
           a.attended_classes, a.total_classes
    FROM students s
    LEFT JOIN marks m ON s.id = m.student_id
    LEFT JOIN attendance a ON s.id = a.student_id
""")

    data = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('full_data.html', data=data)

@app.route('/delete_by_id', methods=['GET', 'POST'])
def delete_by_id():
    if request.method == 'POST':
        student_id = request.form['student_id']

        conn = get_connection()
        cur = conn.cursor()

        try:
            # Delete child records first
            cur.execute("DELETE FROM marks WHERE student_id = %s", (student_id,))
            cur.execute("DELETE FROM attendance WHERE student_id = %s", (student_id,))

            # Delete main student record
            cur.execute("DELETE FROM students WHERE id = %s", (student_id,))

            conn.commit()

        except Exception as e:
            conn.rollback()
            print(e)

        finally:
            cur.close()
            conn.close()

        return redirect('/')

    return render_template('delete_student.html')

if __name__ == '__main__':
    app.run(debug=True)