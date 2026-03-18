import sqlite3

# connect database
conn = sqlite3.connect("student_grade.db")
cursor = conn.cursor()

# ---------------- TABLES ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS principal(
    principal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    username TEXT,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers(
    teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    department TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    department TEXT,
    email TEXT,
    username TEXT,
    password TEXT,
    total_classes INTEGER,
    attended_classes INTEGER,
    attendance_percentage REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS grades(
    student_id INTEGER,
    subject TEXT,
    marks INTEGER,
    grade TEXT
)
""")

conn.commit()

# ---------------- DEFAULT PRINCIPAL ----------------
cursor.execute("SELECT * FROM principal WHERE username='admin'")
if cursor.fetchone() is None:
    cursor.execute("""
    INSERT INTO principal (name, username, password)
    VALUES ('Admin Principal', 'admin', '1234')
    """)
    conn.commit()

# ---------------- GRADE FUNCTION ----------------
def calculate_grade(marks):
    if marks >= 90:
        return "A"
    elif marks >= 80:
        return "B"
    elif marks >= 70:
        return "C"
    elif marks >= 60:
        return "D"
    elif marks >= 35:
        return "P"
    else:
        return "F"

# ---------------- PRINCIPAL ----------------

def add_teacher():
    name = input("Enter teacher name: ")
    department = input("Enter department(BBA,BCA,BCOM): ")

    cursor.execute(
        "INSERT INTO teachers(name,department) VALUES (?,?)",
        (name,department)
    )
    conn.commit()
    print("Teacher added!")

def view_teachers():
    cursor.execute("SELECT * FROM teachers")
    for row in cursor.fetchall():
        print(f"ID:{row[0]} | Name:{row[1]} | Dept:{row[2]}")

def principal_menu():
    while True:
        print("\n--- Principal Menu ---")
        print("1 Add Teacher")
        print("2 View Teachers")
        print("3 Logout")

        ch = input("Choice: ")

        if ch == "1":
            add_teacher()
        elif ch == "2":
            view_teachers()
        elif ch == "3":
            break
        else:
            print("Invalid")

def principal_login():
    u = input("Username: ")
    p = input("Password: ")

    cursor.execute("SELECT * FROM principal WHERE username=? AND password=?", (u,p))
    if cursor.fetchone():
        print("Login Success")
        principal_menu()
    else:
        print("Invalid Login")

# ---------------- TEACHER ----------------

def add_student():
    name = input("Name: ")
    dept = input("Department(BBA,BCA,BCOM): ")
    email = input("Email: ")
    username = input("Username: ")
    password = input("Password: ")

    total = int(input("Total Classes: "))
    attended = int(input("Attended Classes: "))

    if total == 0:
        attendance = 0
    else:
        attendance = (attended / total) * 100

    if attendance < 75:
        print("⚠ Attendance below 75%")

    cursor.execute("""
    INSERT INTO students(name,department,email,username,password,total_classes,attended_classes,attendance_percentage)
    VALUES (?,?,?,?,?,?,?,?)
    """,(name,dept,email,username,password,total,attended,attendance))

    conn.commit()
    print("Student Added!")

def add_grade():
    sid = int(input("Student ID: "))
    subject = input("Subject: ")
    marks = int(input("Marks: "))

    grade = calculate_grade(marks)

    cursor.execute("INSERT INTO grades VALUES (?,?,?,?)",(sid,subject,marks,grade))
    conn.commit()
    print("Grade Added!")

def view_students():
    cursor.execute("SELECT * FROM students")
    for row in cursor.fetchall():
        print(f"ID:{row[0]} | Name:{row[1]} | Email:{row[3]} | Attendance:{round(row[8],2)}%")

def view_grades():
    cursor.execute("""
    SELECT students.name,grades.subject,grades.marks,grades.grade
    FROM grades
    JOIN students ON students.student_id = grades.student_id
    """)
    for row in cursor.fetchall():
        print(f"{row[0]} | {row[1]} | {row[2]} | {row[3]}")

def search_student():
    sid = input("Enter ID: ")
    cursor.execute("SELECT * FROM students WHERE student_id=?", (sid,))
    row = cursor.fetchone()

    if row:
        print("Name:", row[1])
        print("Email:", row[3])
        print("Attendance:", round(row[8],2), "%")
    else:
        print("Not found")

def low_attendance_students():
    cursor.execute("SELECT student_id,name,attendance_percentage FROM students WHERE attendance_percentage < 75")
    rows = cursor.fetchall()

    if not rows:
        print("No low attendance students")
    else:
        for r in rows:
            print(f"ID:{r[0]} | Name:{r[1]} | Attendance:{round(r[2],2)}%")

def student_report_card():
    sid = int(input("Student ID: "))

    cursor.execute("SELECT * FROM students WHERE student_id=?", (sid,))
    s = cursor.fetchone()

    if not s:
        print("Not found")
        return

    print("\n--- REPORT ---")
    print("Name:", s[1])
    print("Email:", s[3])
    print("Attendance:", round(s[8],2), "%")

    cursor.execute("SELECT subject,marks,grade FROM grades WHERE student_id=?", (sid,))
    grades = cursor.fetchall()

    total = 0
    fail = False

    for g in grades:
        print(f"{g[0]} : {g[1]} ({g[2]})")
        total += g[1]
        if g[1] < 35:
            fail = True

    print("Total:", total)
    avg = total/5
    print("Average:", round(avg,2))

    print("Result:", "FAIL" if fail else "PASS")

def teacher_menu():
    while True:
        print("\n--- Teacher Menu ---")
        print("1 Add Student")
        print("2 Add Grade")
        print("3 View Students")
        print("4 View Grades")
        print("5 Search Student")
        print("6 Low Attendance")
        print("7 Report Card")
        print("8 Logout")

        ch = input("Choice: ")

        if ch == "1":
            add_student()
        elif ch == "2":
            add_grade()
        elif ch == "3":
            view_students()
        elif ch == "4":
            view_grades()
        elif ch == "5":
            search_student()
        elif ch == "6":
            low_attendance_students()
        elif ch == "7":
            student_report_card()
        elif ch == "8":
            break
        else:
            print("Invalid")

# ---------------- STUDENT ----------------

def student_login():
    u = input("Username: ")
    p = input("Password: ")

    cursor.execute("SELECT * FROM students WHERE username=? AND password=?", (u,p))
    s = cursor.fetchone()

    if s:
        student_menu(s[0])
    else:
        print("Invalid")

def student_menu(sid):
    while True:
        print("\n--- Student Menu ---")
        print("1 My Grades")
        print("2 My Attendance")
        print("3 My Report")
        print("4 Logout")

        ch = input("Choice: ")

        if ch == "1":
            cursor.execute("SELECT subject,marks,grade FROM grades WHERE student_id=?", (sid,))
            for r in cursor.fetchall():
                print(f"{r[0]} | {r[1]} | {r[2]}")

        elif ch == "2":
            cursor.execute("SELECT attendance_percentage FROM students WHERE student_id=?", (sid,))
            att = cursor.fetchone()[0]
            print("Attendance:", round(att,2), "%")

        elif ch == "3":
            student_report_card()

        elif ch == "4":
            break
        else:
            print("Invalid")

# ---------------- MAIN ----------------

while True:
    print("\n--- SYSTEM ---")
    print("1 Principal Login")
    print("2 Teacher Menu")
    print("3 Student Login")
    print("4 Exit")

    ch = input("Choice: ")

    if ch == "1":
        principal_login()
    elif ch == "2":
        teacher_menu()
    elif ch == "3":
        student_login()
    elif ch == "4":
        break
    else:
        print("Invalid")

conn.close()