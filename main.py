import customtkinter as ctk
import sqlite3
from datetime import datetime
import tkinter.messagebox as messagebox

ctk.set_appearance_mode("dark")  # Modes: "light", "dark", "system"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"

class AttendanceSystem(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("School Attendance System - 12 Classes")
        self.geometry("1000x700")
        
        # Database setup
        self.conn = sqlite3.connect('attendance.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        
        self.current_class = "1"
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.students = []
        self.attendance = {}
        
        self.create_widgets()
        self.load_students()
        self.load_attendance()

    def create_tables(self):
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS students
                               (class TEXT, roll TEXT PRIMARY KEY, name TEXT)''')
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS attendance
                               (class TEXT, roll TEXT, date TEXT, status TEXT,
                                PRIMARY KEY (class, roll, date))''')
        self.conn.commit()

    def create_widgets(self):
        # Title
        title = ctk.CTkLabel(self, text="School Attendance System", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=20)

        # Theme toggle
        self.theme_switch = ctk.CTkSwitch(self, text="Light Mode", command=self.toggle_theme)
        self.theme_switch.pack()

        # Top frame: Class, Date, Buttons
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(top_frame, text="Class:").pack(side="left", padx=10)
        self.class_var = ctk.CTkComboBox(top_frame, values=[str(i) for i in range(1,13)],
                                         command=self.on_class_change, state="readonly")
        self.class_var.set("1")
        self.class_var.pack(side="left", padx=10)

        ctk.CTkLabel(top_frame, text="Date (YYYY-MM-DD):").pack(side="left", padx=10)
        self.date_entry = ctk.CTkEntry(top_frame, width=120)
        self.date_entry.insert(0, self.current_date)
        self.date_entry.pack(side="left", padx=10)

        self.add_btn = ctk.CTkButton(top_frame, text="Add Student", command=self.add_student_dialog)
        self.add_btn.pack(side="left", padx=10)

        self.mark_btn = ctk.CTkButton(top_frame, text="Mark Attendance", command=self.mark_attendance)
        self.mark_btn.pack(side="left", padx=10)

        self.report_btn = ctk.CTkButton(top_frame, text="View Report", command=self.show_report)
        self.report_btn.pack(side="left", padx=10)

        # Students list
        list_frame = ctk.CTkFrame(self)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(list_frame, text="Students List", font=ctk.CTkFont(size=16, weight="bold")).pack()
        self.students_listbox = ctk.CTkTextbox(list_frame, height=150)
        self.students_listbox.pack(fill="both", expand=True, pady=10)

        # Attendance checkboxes frame
        att_frame = ctk.CTkFrame(self)
        att_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(att_frame, text="Mark Attendance (Present ✓)", font=ctk.CTkFont(size=16, weight="bold")).pack()
        self.att_check_vars = {}
        self.att_frame_scroll = ctk.CTkScrollableFrame(att_frame, height=200)
        self.att_frame_scroll.pack(fill="both", expand=True)

        # Status
        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.pack(pady=10)

    def toggle_theme(self):
        mode = "light" if ctk.get_appearance_mode() == "dark" else "dark"
        ctk.set_appearance_mode(mode)

    def on_class_change(self, class_num):
        self.current_class = class_num
        self.load_students()
        self.load_attendance()

    def load_students(self):
        self.cursor.execute("SELECT roll, name FROM students WHERE class=?", (self.current_class,))
        self.students = self.cursor.fetchall()
        self.update_students_list()

    def update_students_list(self):
        self.students_listbox.delete("1.0", "end")
        for roll, name in self.students:
            self.students_listbox.insert("end", f"Roll: {roll} - {name}\n")

    def add_student_dialog(self):
        dialog = ctk.CTkInputDialog(text="Enter Roll No. (e.g., 1):", title="Add Student")
        roll = dialog.get_input()
        if not roll: return

        dialog = ctk.CTkInputDialog(text="Enter Name:", title="Add Student")
        name = dialog.get_input()
        if not name: return

        try:
            self.cursor.execute("INSERT OR REPLACE INTO students (class, roll, name) VALUES (?, ?, ?)",
                                (self.current_class, roll, name))
            self.conn.commit()
            self.load_students()
            messagebox.showinfo("Success", "Student added!")
        except:
            messagebox.showerror("Error", "Student with this roll already exists!")

    def remove_student(self, roll):
        self.cursor.execute("DELETE FROM students WHERE class=? AND roll=?", (self.current_class, roll))
        self.conn.commit()
        self.load_students()
        self.load_attendance()

    def load_attendance(self):
        date = self.date_entry.get()
        self.cursor.execute("SELECT roll, status FROM attendance WHERE class=? AND date=?", (self.current_class, date))
        self.attendance = {row[0]: row[1] == 'Present' for row in self.cursor.fetchall()}
        self.update_attendance_frame()

    def update_attendance_frame(self):
        for widget in self.att_frame_scroll.winfo_children():
            widget.destroy()
        self.att_check_vars = {}
        for roll, name in self.students:
            var = ctk.BooleanVar(value=self.attendance.get(roll, False))
            self.att_check_vars[roll] = var
            frame = ctk.CTkFrame(self.att_frame_scroll)
            frame.pack(fill="x", pady=2)
            chk = ctk.CTkCheckBox(frame, text=f"Roll {roll}: {name}", variable=var)
            chk.pack(side="left")
            del_btn = ctk.CTkButton(frame, text="Remove", width=80, command=lambda r=roll: self.remove_student(r))
            del_btn.pack(side="right", padx=10)

    def mark_attendance(self):
        date = self.date_entry.get()
        if not date:
            messagebox.showerror("Error", "Enter a valid date (YYYY-MM-DD)!")
            return
        for roll, var in self.att_check_vars.items():
            status = 'Present' if var.get() else 'Absent'
            self.cursor.execute("INSERT OR REPLACE INTO attendance (class, roll, date, status) VALUES (?, ?, ?, ?)",
                                (self.current_class, roll, date, status))
        self.conn.commit()
        self.load_attendance()
        messagebox.showinfo("Success", "Attendance marked!")

    def show_report(self):
        date = self.date_entry.get()
        self.cursor.execute("SELECT roll, name, status FROM attendance a JOIN students s ON a.roll=s.roll WHERE a.class=? AND a.date=?",
                            (self.current_class, date))
        rows = self.cursor.fetchall()
        if not rows:
            messagebox.showinfo("Report", "No attendance data for this date/class.")
            return
        
        present = sum(1 for r in rows if r[2] == 'Present')
        perc = (present / len(rows)) * 100
        
        report = f"Report for Class {self.current_class} on {date}:\n\n"
        for roll, name, status in rows:
            report += f"Roll {roll}: {name} - {status}\n"
        report += f"\nPresent: {present}/{len(rows)} ({perc:.1f}%)"
        messagebox.showinfo("Attendance Report", report)

    def destroy(self):
        self.conn.close()
        super().destroy()

if __name__ == "__main__":
    app = AttendanceSystem()
    app.mainloop()
