import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from datetime import date, datetime
import matplotlib.pyplot as plt

USERS = {'teacher': {'id': 'teacher', 'password': 'password'}, 'student': {'id': 'student', 'password': 'password'}}

ATTENDANCE_FILE = 'attendance_data.csv'
LEAVE_REQUESTS_FILE = 'leave_requests_data.csv'


def load_attendance_data():
    try:
        return pd.read_csv(ATTENDANCE_FILE)
    except FileNotFoundError:
        return pd.DataFrame(columns=['Date', 'StudentID', 'Status'])


def save_attendance_data(attendance_data):
    attendance_data.to_csv(ATTENDANCE_FILE, index=False)


def load_leave_requests_data():
    try:
        return pd.read_csv(LEAVE_REQUESTS_FILE)
    except FileNotFoundError:
        return pd.DataFrame(columns=['Date', 'StudentID', 'Status'])


def save_leave_requests_data(leave_requests_data):
    leave_requests_data.to_csv(LEAVE_REQUESTS_FILE, index=False)


def login(entry_username, entry_password, root):
    username = entry_username.get()
    password = entry_password.get()

    if username in USERS and USERS[username]['password'] == password:
        show_dashboard(username, root)
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")


def show_dashboard(user_type, root):
    login_frame.destroy()

    if user_type == 'teacher':
        create_teacher_dashboard(root)
    elif user_type == 'student':
        create_student_dashboard(root)


def create_teacher_dashboard(root):
    #For teacher to mark attendance as absent/present
    def mark_absent():
        student_id = combo_students.get()
        selected_date = date_picker.get()

        if student_id == "Select Student" or not selected_date:
            messagebox.showwarning("Mark Absent", "Please select a student and a date.")
            return

        # Check if attendance already marked for the selected date
        if selected_date in load_attendance_data()['Date'].values:
            messagebox.showinfo("Mark Absent", f"Attendance already marked for {selected_date}.")
            return

        # Mark attendance as 'Absent'
        attendance_data = load_attendance_data()._append({'Date': selected_date, 'StudentID': student_id, 'Status': 'Absent'},ignore_index=True)
        save_attendance_data(attendance_data)
        messagebox.showinfo("Mark Absent", f"{student_id} marked as Absent for {selected_date}.")

    def mark_attendance():
        student_id = combo_students.get()
        selected_date = date_picker.get()

        if student_id == "Select Student" or not selected_date:
            messagebox.showwarning("Mark Attendance", "Please select a student and a date.")
            return

        # Check if attendance already marked for the selected date
        if selected_date in load_attendance_data()['Date'].values:
            messagebox.showinfo("Mark Attendance", f"Attendance already marked for {selected_date}.")
            return

        # Mark attendance
        attendance_data = load_attendance_data()._append({'Date': selected_date, 'StudentID': student_id, 'Status':'Present'},ignore_index=True)
        save_attendance_data(attendance_data)
        messagebox.showinfo("Mark Attendance", f"Attendance marked for {selected_date} for {student_id}.")

    def approve_leave():
        selected_item = tree_leave_requests.selection()
        if not selected_item:
            messagebox.showwarning("Approve Leave", "Please select a leave request.")
            return
        leave_request = tree_leave_requests.item(selected_item, 'values')
        leave_date, student_id, _ = leave_request

        # Update leave request status to 'Approved'
        leave_requests_data = load_leave_requests_data()
        leave_requests_data.loc[
            (leave_requests_data['Date'] == leave_date) & (leave_requests_data['StudentID'] == student_id),
            'Status'] = 'Approved'
        # Remove the leave request from the treeview
        tree_leave_requests.delete(selected_item)

        save_leave_requests_data(leave_requests_data)
        messagebox.showinfo("Approve Leave", "Leave request approved.")

        # Refresh the teacher's leave requests treeview
        refresh_leave_requests_tree(tree_leave_requests)

    def view_low_attendance():
        min_attendance_percentage = 75

        # Group by student and calculate attendance percentage for each student
        student_attendance = load_attendance_data().groupby('StudentID')['Status'].apply(
            lambda x: (x == 'Present').mean() * 100)

        # Filter students with attendance less than the minimum
        low_attendance_students = student_attendance[student_attendance < min_attendance_percentage]

        if low_attendance_students.empty:
            messagebox.showinfo("Low Attendance", "No students found with attendance less than 75%.")
        else:
            messagebox.showinfo("Low Attendance", f"Students with less than 75% attendance:\n{low_attendance_students}")

    def refresh_leave_requests_tree(tree_leave_requests):
        for item in tree_leave_requests.get_children():
            tree_leave_requests.delete(item)

        leave_requests_data = load_leave_requests_data()
        for _, leave_request in leave_requests_data.iterrows():
            tree_leave_requests.insert('', 'end', values=(
                leave_request['Date'], leave_request['StudentID'], leave_request['Status']))

    teacher_frame = ttk.Frame(root, padding="10")
    teacher_frame.grid(row=0, column=0, padx=50, pady=50)

    ttk.Label(teacher_frame, text="Mark Attendance").grid(row=0, column=0, pady=10, columnspan=2)
    ttk.Label(teacher_frame, text="Mark Absent").grid(row=9, column=0, pady=10, columnspan=4)

    button_mark_absent = ttk.Button(teacher_frame, text="Mark Absent", command=mark_absent)
    button_mark_absent.grid(row=10, column=0, columnspan=4, pady=5)

    combo_students = ttk.Combobox(teacher_frame, values=list(USERS.keys()))
    combo_students.grid(row=1, column=0, pady=5, padx=5)
    combo_students.set("Select Student")

    date_picker_label = ttk.Label(teacher_frame, text="Select Date:")
    date_picker_label.grid(row=1, column=1, pady=5, padx=5)
    date_picker = ttk.Entry(teacher_frame)
    date_picker.grid(row=1, column=2, pady=5, padx=5)
    date_picker.insert(0, date.today().strftime("%Y-%m-%d"))

    button_mark_attendance = ttk.Button(teacher_frame, text="Mark Attendance", command=mark_attendance)
    button_mark_attendance.grid(row=1, column=3, pady=5, padx=5)

    ttk.Separator(teacher_frame, orient=tk.HORIZONTAL).grid(row=2, column=0, columnspan=4, sticky="ew", pady=10)

    ttk.Label(teacher_frame, text="Leave Requests").grid(row=3, column=0, pady=10, columnspan=4)

    tree_leave_requests = ttk.Treeview(teacher_frame, columns=('Date', 'StudentID', 'Status'), show='headings')
    tree_leave_requests.heading('Date', text='Date')
    tree_leave_requests.heading('StudentID', text='StudentID')
    tree_leave_requests.heading('Status', text='Status')
    tree_leave_requests.grid(row=4, column=0, columnspan=4, pady=5)

    button_approve_leave = ttk.Button(teacher_frame, text="Approve Leave", command=approve_leave)
    button_approve_leave.grid(row=5, column=0, columnspan=4, pady=5)

    ttk.Separator(teacher_frame, orient=tk.HORIZONTAL).grid(row=6, column=0, columnspan=4, sticky="ew", pady=10)

    ttk.Label(teacher_frame, text="View Students with < 75% Attendance").grid(row=7, column=0, pady=10, columnspan=4)

    button_view_low_attendance = ttk.Button(teacher_frame, text="View Low Attendance", command=view_low_attendance)
    button_view_low_attendance.grid(row=8, column=0, columnspan=4, pady=5)

    # Populate the treeview with leave requests
    refresh_leave_requests_tree(tree_leave_requests)

def create_student_dashboard(root):
    student_frame = ttk.Frame(root, padding="10")
    student_frame.grid(row=0, column=0, padx=50, pady=50)

    ttk.Label(student_frame, text="View Attendance").grid(row=0, column=0, pady=10, columnspan=2)

    button_view_attendance = ttk.Button(student_frame, text="View My Attendance", command=lambda: view_attendance())
    button_view_attendance.grid(row=1, column=0, pady=5, padx=5)

    ttk.Separator(student_frame, orient=tk.HORIZONTAL).grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)

    ttk.Label(student_frame, text="Leave Requests").grid(row=3, column=0, pady=10, columnspan=2)

    button_submit_leave = ttk.Button(student_frame, text="Submit Leave Request", command=lambda: submit_leave())
    button_submit_leave.grid(row=4, column=0, pady=5, padx=5)

    ttk.Separator(student_frame, orient=tk.HORIZONTAL).grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

    ttk.Label(student_frame, text="Attendance Analysis").grid(row=6, column=0, pady=10, columnspan=2)

    button_view_attendance_analysis = ttk.Button(student_frame, text="View Attendance Analysis",command=lambda: view_attendance_analysis())
    button_view_attendance_analysis.grid(row=7, column=0, pady=5, padx=5)

    button_classes_needed = ttk.Button(student_frame, text="Classes Needed for 75%",command=lambda: classes_needed())
    button_classes_needed.grid(row=8, column=0, pady=5, padx=5)

    button_classes_can_miss = ttk.Button(student_frame, text="Classes Can Miss (Above 75%)",command=lambda: classes_can_miss())
    button_classes_can_miss.grid(row=9, column=0, pady=5, padx=5)

    ttk.Separator(student_frame, orient=tk.HORIZONTAL).grid(row=10, column=0, columnspan=2, sticky="ew", pady=10)
    ttk.Label(student_frame, text="Attendance Trends").grid(row=11, column=0, pady=10, columnspan=2)

    button_view_attendance_trends = ttk.Button(student_frame, text="View Attendance Trends",command=lambda: view_attendance_trends())
    button_view_attendance_trends.grid(row=12, column=0, pady=5, padx=5)

#For Student Attendance and Trends
def view_attendance():
    student_id = 'student'  # Assuming the student ID is fixed for this example
    student_attendance = load_attendance_data()[load_attendance_data()['StudentID'] == student_id]

    if student_attendance.empty:
        messagebox.showinfo("View Attendance", "No attendance records found.")
    else:
        messagebox.showinfo("View Attendance", f"Your attendance:\n{student_attendance}")


def view_attendance_trends():
    student_id = 'student'  # Assuming the student ID is fixed for this example
    student_attendance = load_attendance_data()[load_attendance_data()['StudentID'] == student_id]

    if student_attendance.empty:
        messagebox.showinfo("Attendance Trends", "No attendance records found.")
    else:
        plt.figure(figsize=(8, 5))
        plt.plot(student_attendance['Date'], student_attendance['Status'], marker='o')
        plt.title("Attendance Trends")
        plt.xlabel("Date")
        plt.ylabel("Attendance Status")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        plt.show()


def submit_leave():
    leave_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    leave_requests_data = load_leave_requests_data()._append({'Date': leave_date, 'StudentID': 'student', 'Status': 'Pending'},ignore_index=True)
    save_leave_requests_data(leave_requests_data)
    messagebox.showinfo("Leave Submission", f"Leave submitted for {leave_date}. Pending approval from the teacher.")


def view_attendance_analysis():
    student_id = 'student'
    student_attendance = load_attendance_data()[load_attendance_data()['StudentID'] == student_id]

    if student_attendance.empty:
        messagebox.showinfo("Attendance Analysis", "No attendance records found.")
    else:
        total_classes = len(student_attendance)
        present_classes = (student_attendance['Status'] == 'Present').sum()
        attendance_percentage = (present_classes / total_classes) * 100

        messagebox.showinfo("Attendance Analysis",f"Total Classes: {total_classes}\nPresent Classes: {present_classes}\n"f"Attendance Percentage: {attendance_percentage:.2f}%\n\n")


def classes_needed():
    student_id = 'student'
    student_attendance = load_attendance_data()[load_attendance_data()['StudentID'] == student_id]

    if student_attendance.empty:
        messagebox.showinfo("Classes Needed", "No attendance records found.")
    else:
        total_classes = len(student_attendance)
        present_classes = (student_attendance['Status'] == 'Present').sum()
        classes_needed = int(((0.75 * total_classes) - present_classes)/0.25)

        messagebox.showinfo("Classes Needed", f"To reach 75% attendance:\nClasses Needed: {classes_needed}")


def classes_can_miss():
    student_id = 'student'  # Assuming the student ID is fixed for this example
    student_attendance = load_attendance_data()[load_attendance_data()['StudentID'] == student_id]

    if student_attendance.empty:
        messagebox.showinfo("Classes Can Miss", "No attendance records found.")
    else:
        total_classes = len(student_attendance)
        present_classes = (student_attendance['Status'] == 'Present').sum()
        classes_can_miss = int((present_classes / 0.25) - total_classes)
        if present_classes < 0.75 * total_classes:
            classes_can_miss = 0

        messagebox.showinfo("Classes Can Miss", f"Classes you can miss while staying above 75%:\n"f"Classes Can Miss: {classes_can_miss}")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Student Attendance Analysis System")

    # Initialize attendance data
    attendance_data = load_attendance_data()

    # Initialize leave requests data
    leave_requests_data = load_leave_requests_data()

    # Create login frame
    login_frame = ttk.Frame(root, padding="10")
    login_frame.grid(row=0, column=0, padx=50, pady=50)


    label_username = ttk.Label(login_frame, text="Attendance System")
    label_username.grid(row=0, column=0, pady=5,columnspan=2)

    label_username = ttk.Label(login_frame, text="Username:")
    label_username.grid(row=1, column=0, pady=5, sticky="e")
    entry_username = ttk.Entry(login_frame)
    entry_username.grid(row=1, column=1, pady=5)

    label_password = ttk.Label(login_frame, text="Password:")
    label_password.grid(row=2, column=0, pady=5, sticky="e")
    entry_password = ttk.Entry(login_frame, show="*")
    entry_password.grid(row=2, column=1, pady=5)

    button_login = ttk.Button(login_frame, text="Login", command=lambda: login(entry_username, entry_password, root))
    button_login.grid(row=3, column=0, columnspan=2, pady=10)

    root.mainloop()
