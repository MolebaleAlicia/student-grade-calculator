import threading
from Deliverable_1 import read_csv_file, validateData, displayData, fileName

QUIZ_WEIGHT = 0.10
PROJECT_WEIGHT = 0.20
EXAM_WEIGHT = 0.50
PRACTICAL_WEIGHT = 0.20

def calculate_final_grade(student):
    try:
        quiz = float(student.get("Quiz", 0))
    except (ValueError, TypeError):
        quiz = 0
    try:
        project = float(student.get("Project", 0))
    except (ValueError, TypeError):
        project = 0
    try:
        final_exam = float(student.get("FinalExam", 0))
    except (ValueError, TypeError):
        final_exam = 0
    try:
        practical = float(student.get("Practical", 0))
    except (ValueError, TypeError):
        practical = 0

    final_grade = (quiz * QUIZ_WEIGHT) + (project * PROJECT_WEIGHT) + (final_exam * EXAM_WEIGHT) + (practical * PRACTICAL_WEIGHT)
    return round(final_grade, 2)

def calculate_all_grades(records):
    for student in records:
        grade = calculate_final_grade(student)
        student["FinalGrade"] = grade
        student["Status"] = "Pass" if grade >= 50 else "Fail"
    return records

def calculate_grades_multithreaded(records, number_of_threads = 4):
    lock = threading.Lock()

    def worker(group):
        for student in group:
            grade = calculate_final_grade(student)
            with lock:
                student["FinalGrade"] = grade
                student["Status"] = "Pass" if grade >= 50 else "Fail"

    if len(records) == 0:
        return records

    chunk_size = max(1, len(records) // number_of_threads)
    chunks = [records[i:i + chunk_size] for i in range(0, len(records), chunk_size)]

    threads = []
    for chunk in chunks:
        thread = threading.Thread(target=worker, args = (chunk,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return records

def display_grades(records):
    if len(records) == 0:
        print("There is no data to show.")
        return
    
    print("\n Final Grades ")
    for student in records:
        print("Student ID:",    student.get("StudentID"))
        print("Name:",          student.get("Name"))
        print("Surname:",       student.get("Surname"))
        print("Module:",        student.get("Module"))
        print("Final Grade:",   student.get("FinalGrade"))
        print("Status:",        student.get("Status"))
        

if __name__ == "__main__":
    raw_data = read_csv_file(fileName)
    if len(raw_data) > 0:
        validated_data = validateData(raw_data)
        displayData(validated_data)
        final_data = calculate_grades_multithreaded(validated_data)
        display_grades(final_data)
    else:
        print("There has not been any data loaded.")
