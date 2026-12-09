import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from Deliverable_1 import read_csv_file, validateData, save_data_to_csv, fileName
from Deliverable_2 import calculate_all_grades, QUIZ_WEIGHT, PROJECT_WEIGHT, EXAM_WEIGHT, PRACTICAL_WEIGHT

student_records = []

MODULE_OPTIONS = [
    "C++ Programming",
    "Database Systems",
    "Python Programming",
    "Web Development",
    "Networks",
]


ASSESSMENT_FIELDS = {
    f"Quiz({int(QUIZ_WEIGHT * 100)}%)":             "Quiz",
    f"Project({int(PROJECT_WEIGHT * 100)}%)":       "Project",
    f"Final Exam({int(EXAM_WEIGHT * 100)}%)":       "FinalExam",
    f"Practical({int(PRACTICAL_WEIGHT * 100)}%)":   "Practical",
}

COLUMN_HEADERS = {
    "StudentID":    "Student No",
    "Name":         "Name",
    "Surname":      "Surname",
    "Module":       "Module",
    "Quiz":         f"Quiz({int(QUIZ_WEIGHT * 100)}%)",
    "Project":      f"Project({int(PROJECT_WEIGHT * 100)}%)",
    "FinalExam":    f"Final Exam({int(EXAM_WEIGHT * 100)}%)",
    "Practical":    f"Practical({int(PRACTICAL_WEIGHT * 100)}%)",
    "FinalGrade":   "Overall Grade",
}

DISPLAY_COLUMNS = ["StudentID", "Name", "Surname", "Module", "Quiz", "Project", "FinalExam", "Practical", "FinalGrade"]


def load_all_records():
    global student_records
    raw_data = read_csv_file(fileName)
    if len(raw_data) == 0:
        student_records = []
        return
    validated = validateData(raw_data)
    student_records = calculate_all_grades(validated)


def save_all_records():
    save_data_to_csv(student_records, fileName)


def open_capture_window():
    load_all_records()

    capture_win = tk.Toplevel(root)
    capture_win.title("Capture Student Marks")
    capture_win.geometry("340x430")

    entries = {}
    row = 0

    for label_text in ["Student No", "Name", "Surname"]:
        tk.Label(capture_win, text = label_text + ":").grid(row = row, column = 0, padx = 10, pady = 6, sticky = "w")
        entry_box = tk.Entry(capture_win)
        entry_box.grid(row = row, column = 1, padx = 10, pady = 6)
        entries[label_text] = entry_box
        row += 1

    tk.Label(capture_win, text = "Module:").grid(row = row, column = 0, padx = 10, pady = 6, sticky = "w")
    module_var = tk.StringVar(value = MODULE_OPTIONS[0])
    module_dropdown = ttk.Combobox(capture_win, textvariable = module_var, values = MODULE_OPTIONS, state = "readonly")
    module_dropdown.grid(row = row, column = 1, padx = 10, pady = 6)
    row += 1

    assessment_labels = [
        f"Quiz({int(QUIZ_WEIGHT * 100)}%)",
        f"Project({int(PROJECT_WEIGHT * 100)}%)",
        f"Final Exam({int(EXAM_WEIGHT * 100)}%)",
        f"Practical({int(PRACTICAL_WEIGHT * 100)}%)",
    ]
    for label_text in assessment_labels:
        tk.Label(capture_win, text = label_text + ":").grid(row = row, column = 0, padx = 10, pady = 6, sticky = "w")
        entry_box = tk.Entry(capture_win)
        entry_box.grid(row = row, column = 1, padx = 10, pady = 6)
        entries[label_text] = entry_box
        row += 1

    def save_new_student():
        global student_records

        student_no = entries["Student No"].get().strip()
        name = entries["Name"].get().strip()
        surname = entries["Surname"].get().strip()

        if student_no == "" or name == "" or surname == "":
            messagebox.showerror("Missing Information", "Student No, Name and Surname are required.")
            return

        new_student = {
            "StudentID":    student_no,
            "Name":         name,
            "Surname":      surname,
            "Module":       module_var.get(),
            "Quiz":         entries[assessment_labels[0]].get().strip(),
            "Project":      entries[assessment_labels[1]].get().strip(),
            "FinalExam":    entries[assessment_labels[2]].get().strip(),
            "Practical":    entries[assessment_labels[3]].get().strip(),
        }

        student_records.append(new_student)
        student_records = validateData(student_records)
        student_records = calculate_all_grades(student_records)
        save_all_records()

        saved_record = student_records[-1]
        status_label.config(text = f"Saved. Overall Grade: {saved_record['FinalGrade']}")

    save_button = tk.Button(capture_win, text = "Save", width = 20, bg = "#2e7d32", fg = "white", command = save_new_student)
    save_button.grid(row = row, column = 0, columnspan = 2, pady = (18, 4))
    row += 1

    status_label = tk.Label(capture_win, text = " ", fg = "#2e7d32")
    status_label.grid(row = row, column = 0, columnspan = 2, pady = (0, 10))


def open_view_delete_window():
    load_all_records()

    view_win = tk.Toplevel(root)
    view_win.title("View / Delete Students")
    view_win.geometry("860x420")

    tree = ttk.Treeview(view_win, columns = DISPLAY_COLUMNS, show = "headings")
    for column_name in DISPLAY_COLUMNS:
        tree.heading(column_name, text = COLUMN_HEADERS[column_name])
        tree.column(column_name, width = 85, anchor = "center")
    tree.pack(fill = "both", expand = True, padx = 10, pady = 10)

    def refresh_tree():
        for row in tree.get_children():
            tree.delete(row)
        for student in student_records:
            tree.insert("", "end", values=[student.get(col) for col in DISPLAY_COLUMNS])

    refresh_tree()

    empty_label = tk.Label(view_win, text="There are no student records yet. Use 'Capture Student Marks' first.")
    if len(student_records) == 0:
        empty_label.pack(pady=5)

    def delete_selected_record():
        global student_records

        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please click on a record first to select it.")
            return

        values = tree.item(selected_item[0], "values")
        student_id = values[0]
        module = values[3]

        confirm = messagebox.askyesno("Confirm Delete", f"Delete the record for Student {student_id} in {module}?")
        if not confirm:
            return

        student_records = [
            s for s in student_records
            if not (str(s.get("StudentID")) == str(student_id) and str(s.get("Module")) == str(module))
        ]
        save_all_records()
        refresh_tree()
        messagebox.showinfo("Deleted", "The record was deleted.")

    delete_button = tk.Button(view_win, text = "Delete", bg = "#c62828", fg = "white", command = delete_selected_record)
    delete_button.pack(pady = 8, anchor = "e", padx = 10)


def open_search_update_window():
    load_all_records()

    search_win = tk.Toplevel(root)
    search_win.title("Search & Update Marks")
    search_win.geometry("780x480")

    top_frame = tk.Frame(search_win)
    top_frame.pack(fill = "x", padx = 10, pady = 10)
    tk.Label(top_frame, text = "Search by Student No:").pack(side = "left")
    search_entry = tk.Entry(top_frame, width = 25)
    search_entry.pack(side = "left", padx = 8)

    tree = ttk.Treeview(search_win, columns = DISPLAY_COLUMNS, show = "headings", height = 6)
    for column_name in DISPLAY_COLUMNS:
        tree.heading(column_name, text = COLUMN_HEADERS[column_name])
        tree.column(column_name, width = 80, anchor = "center")
    tree.pack(fill = "both", expand = True, padx = 10, pady = 5)

    bottom_frame = tk.Frame(search_win)
    bottom_frame.pack(pady = 15)

    tk.Label(bottom_frame, text = "Select Assessment:").grid(row = 0, column = 0, sticky = "w", pady = 5, padx = 5)
    assessment_var = tk.StringVar(value = list(ASSESSMENT_FIELDS.keys())[0])
    assessment_dropdown = ttk.Combobox(bottom_frame, textvariable = assessment_var, values = list(ASSESSMENT_FIELDS.keys()), state = "readonly", width = 20)
    assessment_dropdown.grid(row = 0, column = 1, pady = 5, padx = 5)

    tk.Label(bottom_frame, text = "New Mark:").grid(row = 1, column = 0, sticky = "w", pady = 5, padx = 5)
    new_mark_entry = tk.Entry(bottom_frame, width = 22)
    new_mark_entry.grid(row = 1, column = 1, pady = 5, padx= 5)

    def perform_search():
        for row in tree.get_children():
            tree.delete(row)
        search_id = search_entry.get().strip()

        if search_id == "":
            messagebox.showwarning("Empty Search", "Please type a Student No first.")
            return

        matches = [s for s in student_records if str(s.get("StudentID")) == search_id]

        if len(matches) == 0:
            messagebox.showinfo("Not Found", "Student not found")
            return

        for student in matches:
            tree.insert("", "end", values=[student.get(col) for col in DISPLAY_COLUMNS])

    def update_mark():
        global student_records

        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please click on a record in the table first.")
            return

        new_mark_value = new_mark_entry.get().strip()
        if new_mark_value == "":
            messagebox.showwarning("Missing Mark", "Please enter a new mark.")
            return

        values = tree.item(selected_item[0], "values")
        student_id = values[0]
        module = values[3]
        field_label = assessment_var.get()
        field_name = ASSESSMENT_FIELDS[field_label]

        for record in student_records:
            if str(record.get("StudentID")) == str(student_id) and record.get("Module") == module:
                record[field_name] = new_mark_value

        student_records = validateData(student_records)
        student_records = calculate_all_grades(student_records)
        save_all_records()

        messagebox.showinfo("Success", f"{field_label} updated successfully")
        new_mark_entry.delete(0, tk.END)
        perform_search()

    search_button = tk.Button(top_frame, text = "Search", command = perform_search)
    search_button.pack(side = "left", padx = 8)

    update_button = tk.Button(bottom_frame, text = "Update Mark", bg = "#2e7d32", fg = "white", command = update_mark)
    update_button.grid(row = 2, column = 0, columnspan = 2, pady = 15)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Eduvos Student Grade Calculator")
    root.geometry("420x430")

    tk.Label(root, text = "\U0001F393  Eduvos Student Grade Calculator", font = ("Arial", 15, "bold")).pack(pady = (25, 0))
    tk.Label(root, text = "(2026 Final Project 2)", font = ("Arial", 12, "bold")).pack()
    tk.Label(root, text = "Manage Student Marks Easily", font = ("Arial", 9), fg = "gray").pack(pady = (2, 20))

    tk.Button(root, text = "Capture Student Marks", width = 28, bg = "#2e7d32", fg = "white", command = open_capture_window).pack(pady = 8)
    tk.Button(root, text = "View / Delete Records", width = 28, bg = "#cfe8f3", command = open_view_delete_window).pack(pady = 8)
    tk.Button(root, text = "Search / Update Records", width = 28, bg = "#f5a623", command = open_search_update_window).pack(pady = 8)
    tk.Button(root, text = "Close Application", width = 28, bg = "#e53935", fg = "white", command = root.destroy).pack(pady = 8)

    root.mainloop()
