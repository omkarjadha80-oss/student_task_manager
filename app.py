from flask import Flask,request,render_template,redirect , session

from db_config import get_database_connection

# create Flask Application
app = Flask(__name__)

app.secret_key = 'student_task_manager'



# Login page
@app.route('/login', methods=['GET' , 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Create database connection
        connection = get_database_connection()

        # Cursor cursor object
        cursor = connection.cursor(dictionary=True)

        # query

        query = """
            SELECT * FROM users
            WHERE username = %s AND password = %s

        """

        cursor.execute(query, (username , password))

        user = cursor.fetchone()

        cursor.close()

        connection.close()

        # Check if user is authenticated

        if user:

            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            # If user present in session redirect to the dashboard
            return redirect('/')

        else:

            return render_template(
                'login.html',
                error='Invalid username or password'
            )
    
    return render_template(
        'login.html',
        error=None
    )


# Logout route

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


        


# Dashborad(Home page Route)
@app.route('/')
def home():

    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    cursor = connection.cursor()

    # --------------------------------------------------------
    # Total Students 
    # --------------------------------------------------------

    cursor.execute("SELECT COUNT(*) FROM students ")

    total_students = cursor.fetchone()[0]



    # --------------------------------------------------------
    # Total Task 
    # --------------------------------------------------------
    
    cursor.execute("SELECT COUNT(*) FROM tasks ")
    
    total_tasks = cursor.fetchone()[0]

    # --------------------------------------------------------
    # Total Attendance Records  
    # --------------------------------------------------------
        
    cursor.execute("SELECT COUNT(*) FROM attendance ")
        
    total_attendance = cursor.fetchone()[0]



    # --------------------------------------------------------
    # Total Tasks Assigment
    # --------------------------------------------------------
       
    cursor.execute("SELECT COUNT(*) FROM student_tasks ")
       
    total_assigments = cursor.fetchone()[0]

    cursor.close()

    connection.close()

   # Load Dashboard page
    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assigments=total_assigments
    )




# Add student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

    # Check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    #Create a Database Connection
    connection = get_database_connection()

    # Create a Cursor Object 
    cursor = connection.cursor( dictionary=True)

    if request.method == 'POST':

        # Get from data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL insert query to add student data
        query="""
            INSERT INTO students 
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name,
                admission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, %s, CURRENT_DATE())
        """

        #Execute query
        cursor.execute(
            query,
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name
            )
        )

        # Save changes 
        connection.commit()

        # Close connection
        cursor.close()

        connection.close()

        # Redirect to students list page
        return redirect('/students')

    # Load Page
    return render_template('add_student.html')


#Student list page
@app.route('/students')
def students_list():

    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    #create a Database Connection
    connection = get_database_connection()

    #create Cursor Object
    cursor = connection.cursor( dictionary=True)

    #SQL query to fetch all students
    query = """
        SELECT * FROM students
        ORDER BY student_id DESC
    """

    #Execute query
    cursor.execute(query)

    #Fetch all students 
    students = cursor.fetchall()

    #Close the cursor and connection
    cursor.close()

    connection.close()

    #Send data to HTML page
    return render_template(
    'students.html',
    students=students
)
 


#Edit Student Page 
@app.route('/edit_student/<int:student_id>/', methods=['GET', 'POST'])
def edit_student(student_id):

    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # Create a Database Connection
    connection = get_database_connection()

    # Create a Cursor Object
    cursor =connection.cursor(dictionary=True)

    #Check form Submission
    if request.method == 'POST':

        #Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL upadate  query 
        query = """
            UPDATE students
            SET 
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """

        #Execute query
        cursor.execute(
            query,
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name, 
                student_id
            )
        )

        #Save changes
        connection.commit()

        #Close connection
        cursor.close()
        connection.close()

        #Redirect to students list 
        return redirect('/students')

    # Fetch Existing Student Data
    query = """
        SELECT * FROM students
        WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))

    #Fetch single Student
    student = cursor.fetchone()

    #Close connection
    cursor.close()
    connection.close()

    return render_template(
        'edit_student.html',
        student=student
    )


#Delete Student route
@app.route('/delete_student/<int:student_id>/')
def delete_student(student_id):


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    #Create a Database Connection
    connection = get_database_connection()

    #Create a Cursor Object
    cursor = connection.cursor()

    #SQL query to delete student
    query = """
        DELETE FROM students
        WHERE student_id = %s
    """

    #Execute query
    cursor.execute(query, (student_id,))

    #Save changes
    connection.commit()

    #Close connection
    cursor.close()
    connection.close()

    #Redirect to students list page
    return redirect('/students')


# Attendance Page
@app.route('/attendance/', methods=['GET', 'POST'])
def attendance():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()
    
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remarks']

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES (%s, %s, %s, %s);
        """
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )
        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/attendance')

    query = """
        SELECT *
        FROM students
        ORDER BY first_name ASC
    """
    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        students=student_list
    )


# Attendance report page
@app.route('/attendance_report')
def attendance_report():



    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(query)

    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

#Add Task Page
@app.route('/add_task',methods=['GET','POST'])
def add_task():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    #Save Task
    if request.method == 'POST':

        #Get form data
        task_name = request.form['task_name']
        task_description=request.form['task_description']
        due_date =request.form['due_date'] 
        maximum_marks = request.form['maximum_marks']

        #Create database conneciton
        connection = get_database_connection()

        #create cursor object
        cursor = connection.cursor()

        #Sql INSERT query
        query="""
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        #exexute query
        cursor.execute(
            query,
        (
            task_name,
            task_description,
            due_date,
            maximum_marks
        )
        )

        #save changes
        connection.commit()

        #close connection
        cursor.close()

        connection.close()

        #redirect to the tasks List page
        return redirect ('/tasks')

    return render_template('add_task.html')

#Tasks page
@app.route('/tasks')
def tasks():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary = True)

    #SQL query to fetch all tasks
    query = """
    SELECT * FROM tasks
    ORDER BY task_id DESC
    """

    # execute query 
    cursor.execute(query)

    #fetch tasks
    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load tasks List page
    return render_template(
        'tasks.html',
        tasks=task_list
    )

# Assign task to student
@app.route("/assign_task", methods=["GET", "POST"])
def assign_task():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    # Cursor Object
    cursor = connection.cursor(dictionary=True)

    # Save Assignment
    if request.method == "POST":

        # Get form data
        student_id = request.form["student_id"]
        task_id = request.form["task_id"]
        submission_status = request.form["submission_status"]
        marks_obtained = request.form["marks_obtained"]
        remark = request.form["remark"]

        # SQL INSERT query
        query = """
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remark

            )
        )
        # Save changes 
        connection.commit()

        #Redirect page to the Studnt Tasks Report Page 
        return redirect('/student_tasks') 

    # Fetch student list 
    cursor.execute ("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    # Fetch Tasks list
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    # Close Connection
    cursor.close()

    connection.close()

    # Load page
    return render_template(
        "assign_task.html",
        students=student_list,
        tasks=task_list
    )

# Student Task Report Page
@app.route("/student_tasks")
def student_tasks():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with multiple joins
    query = """
        SELECT

        student_tasks.student_task_id,
        student_tasks.submission_status,
        student_tasks.marks_obtained,
        student_tasks.submission_date,
        student_tasks.remarks,
        

        students.first_name,
        students.last_name,

        tasks.task_name,
        tasks.maximum_marks

    FROM student_tasks

    INNER JOIN students
        ON student_tasks.student_id = students.student_id

    INNER JOIN tasks
        ON student_tasks.task_id = tasks.task_id


        ORDER BY student_tasks.student_task_id DESC
    
    """

    cursor.execute(query)

    # Fetch records 
    task_records = cursor.fetchall()

    # Close Connection 
    cursor.close()

    # Load page 
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )



#Attendance_Summary Report
@app.route('/attendance_summary')
def attendance_summary():

    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query with conditional statement and aggregrate functions
    query = """
        SELECT

            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,

            SUM(
                CASE
                    WHEN attendance_status  = 'Absent'
                    Then 1
                    ELSE 0
                END
            ) AS  total_absent,

            SUM(
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
                END
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC

    """

    #Run query
    cursor.execute(query)

    #fetch attendance summary records
    attendance_summary_records =  cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    return render_template(
            'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )

# Performance Report Page
@app.route('/performance_report')
def performance_report():


    # Check user login 
    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with JOIN, GROUP BY, and aggregate functions
    query = """
        SELECT
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,
            COUNT(student_tasks.student_task_id) AS total_tasks,
            SUM(student_tasks.marks_obtained) AS total_marks,
            AVG(student_tasks.marks_obtained) AS average_marks,
            SUM(
                CASE
                    WHEN student_tasks.submission_status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks
        FROM students
        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id
        GROUP BY
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name
        ORDER BY total_marks DESC
    """

    # Execute query and fetch report data
    cursor.execute(query)
    performance_report_records = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_report_records=performance_report_records
    )



if __name__ == '__main__':

    #Run the Flask Application
    app.run(debug=True)