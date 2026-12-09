import csv
import os

fileName = "studentData.csv"

requiredColumns = ["StudentID", "Name", "Module", "Quiz", "Project", 
"FinalExam", "Practical"]

assessmentColumns = ["Quiz", "Project", "FinalExam", "Practical"]


def read_csv_file(fileName):
    
    records = []
    if not os.path.exists(fileName):
        print(f"Error: File '{fileName}' not found.")
        return records
    try:
        with open(fileName, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            
            if not reader.fieldnames:
                print("Error: File is empty.")
                file.close()
                return records
            
            # Accept the older header names too: StudentName -> Name, StudentSurname -> Surname
            aliases = {"StudentName": "Name", "StudentSurname": "Surname"}
            reader.fieldnames = [aliases.get(name, name) for name in reader.fieldnames]
            
            for column in requiredColumns:
                if column not in reader.fieldnames:
                    print(f"Error: The CSV file is missing the column {column}" )
                    
                    file.close()
                    return records
            
            for row in reader:
                records.append(row)
    
    except PermissionError:
        print(f"Error: I do not have permission to open the file {fileName}")
        return records
    except Exception as error:
        print("Something went wrong while reading the file:", error)
        return records
    
    print("Successfully loaded", len(records), "rows from", fileName)
    return records


def validateData(records):
    clean_list = []
    
    for student in records:
        has_problem = False
        
        for column in assessmentColumns:
            value = student.get(column, "")
            
            if value is None or str(value).strip() == "":
                print("Warning: Student", student.get("StudentID"), "is missing a", column, "mark. Setting it to 0.")
                student[column] = 0
                has_problem = True
                continue
           
            try:
                mark = float(value)
            except ValueError:
                print("Warning: Student", student.get("StudentID"), "has an invalid", column, "mark ('" + str(value) + "'). Setting it to 0.")
                student[column] = 0
                has_problem = True
                continue
            
            if mark < 0 or mark > 100:
                print("Warning: Student", student.get("StudentID"), "has an out-of-range", column, "mark (" + str(mark) + "). Setting it to 0.")
                student[column] = 0
                has_problem = True
            else:
                student[column] = mark
        
        student["DataIssue"] = "Yes" if has_problem else "No"
        clean_list.append(student)
    
    return clean_list


def displayData(records):
    
    if len(records) == 0:
        print("There is no data to show.")
        return
    
    print("\n Student Assessment Data ")
    for student in records:
        print("Student ID:",    student.get("StudentID"))
        print("Name:",          student.get("Name"))
        print("Surname:",       student.get("Surname"))
        print("Module:",        student.get("Module"))
        print("Quiz:",          student.get("Quiz"))
        print("Project:",       student.get("Project"))
        print("Final Exam:",    student.get("FinalExam"))
        print("Practical:",     student.get("Practical"))
        print("Data Issue:",    student.get("DataIssue"))

def save_data_to_csv(records, fileName):
    
    if len(records) == 0:
        print("There is no data to save.")
        return
    
    try:
        columnNames = list(records[0].keys())
        
        with open(fileName, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames = columnNames)
            writer.writeheader()
            for student in records:
                writer.writerow(student)
        
        print("Data was successfully saved to", fileName)
   
    except Exception as error:
        print("Error while saving the file:", error)

if __name__ == "__main__":
    raw_data = read_csv_file(fileName)
    
    if len(raw_data) > 0:
        validated_data = validateData(raw_data)
        displayData(validated_data)
        save_data_to_csv(validated_data, "validated_student_data.csv")
    else:
        print("Their has not been any data loaded.")
