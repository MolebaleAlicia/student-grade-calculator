# Eduvos Student Grade Calculator

A Python desktop application built with Tkinter to record, validate, search, update, and calculate student module grades from CSV data using standardized assessment weightings.

## Screenshots

### Main Menu
![Main Menu](screenshots/main-menu.png)

### Capture Student Marks
![Capture Student Marks](screenshots/capture-marks.png)

### View & Delete Records
![View and Delete Records](screenshots/view-delete.png)

### Search & Update Marks
![Search and Update Marks](screenshots/search-update.png)

### Confirmation of updated record
![Confirmation of updated record](screenshots/updated-record-confirmation.png)

## Features

* **CSV Data Management:** Stores, reads, and validates student assessment records in a CSV file with graceful error handling.
* **Weighted Grade Calculation:** Computes overall student grades using Quiz (10%), Project (20%), Final Exam (50%), and Practical (20%) weightings.
* **Interactive Desktop GUI:** Provides screens to capture marks, view/delete records, and search/update student scores.
* **Missing Data Handling:** Safely handles incomplete or missing marks without crashing.
* **Automated Unit Testing:** Includes `unittest` test cases covering normal calculations, missing values, and invalid inputs[cite: 3, 4, 5, 6, 7, 8].