"""
============================================================================
Program:     Student Record Management System  -  REFACTORED VERSION (Part 2)
Author:      Delite Manawar  (Student ID: L30187745)
Course:      CPSC 50100 - Programming Fundamentals
Assignment:  Week 8 Final Programming Assignment - Debug, Fix, and Refactor
Date:        2026-12-02

Description:
    Object-oriented redesign of student_records_fixed.py. The menu, the
    messages and the output format are identical to the fixed version, but
    the code is organised into classes instead of one top-down loop with
    global variables:
      - Student          one student record (__str__ gives the detail view)
      - GraduateStudent  bonus subclass that adds a thesis_topic
      - StudentRoster    owns the list of students and every menu action;
                         search_by_id() uses binary search
    All state lives in instance attributes; there are no global variables.
============================================================================
"""

import csv


class Student:
    """One student record loaded from the CSV file."""

    def __init__(self, student_id, student_name, major, gpa, total_credits):
        """Store the five fields, cleaning spaces and converting the numbers."""
        self.student_id = student_id.strip()
        self.student_name = student_name.strip()
        self.major = major.strip()
        self.gpa = float(gpa)                       # ValueError if not a number
        self.total_credits = int(total_credits)     # ValueError if not a whole number

    def __str__(self):
        """Return the student's details in the 'Student found!' layout."""
        return (
            f"  Student ID    : {self.student_id}\n"
            f"  Student Name  : {self.student_name}\n"
            f"  Major         : {self.major}\n"
            f"  GPA           : {self.gpa:.2f}\n"
            f"  Total Credits : {self.total_credits}"
        )

    def to_table_row(self, row_number):
        """Return the student as one aligned row of the 'List CSV Contents' table."""
        return (
            f"{row_number:<5}"
            f"{self.student_id:<12}"
            f"{self.student_name:<22}"
            f"{self.major:<24}"
            f"{self.gpa:<6.2f}"
            f"{self.total_credits}"
        )


class GraduateStudent(Student):
    """A student who also has a thesis topic (bonus: inheritance)."""

    def __init__(self, student_id, student_name, major, gpa, total_credits, thesis_topic):
        """Store the usual student fields plus the thesis topic."""
        super().__init__(student_id, student_name, major, gpa, total_credits)
        self.thesis_topic = thesis_topic.strip()

    def __str__(self):
        """Return the normal student details with the thesis topic added at the end."""
        return f"{super().__str__()}\n  Thesis Topic  : {self.thesis_topic}"


class StudentRoster:
    """Manages the collection of students and provides every menu action."""

    REQUIRED_COLUMNS = ("StudentID", "StudentName", "Major", "GPA", "TotalCredits")
    THESIS_COLUMN = "ThesisTopic"       # optional column; a value makes a GraduateStudent
    BANNER_WIDTH = 60
    TABLE_WIDTH = 82
    DETAIL_WIDTH = 40
    NO_DATA_MESSAGE = "No data loaded. Please use Option 1 to read a CSV file first."

    def __init__(self):
        """Start with an empty roster and no file loaded."""
        self.students = []              # students in the same order as the CSV file
        self.students_sorted_by_id = [] # same students sorted by ID, for binary search
        self.csv_loaded = False
        self.csv_filename = ""

    # ----- menu actions ----------------------------------------------------

    def load_csv(self, filename):
        """Load students from a CSV file; return True on success, False on any error."""
        loaded_students = []
        skipped_rows = []
        try:
            with open(filename, newline="", encoding="utf-8") as csv_file:
                csv_reader = csv.DictReader(csv_file)

                missing_columns = self._find_missing_columns(csv_reader.fieldnames)
                if missing_columns:
                    print()
                    print(f"Error: '{filename}' is missing the column(s): "
                          f"{', '.join(missing_columns)}. No records were loaded.")
                    return False

                for line_number, row in enumerate(csv_reader, start=2):  # line 1 is the header
                    try:
                        loaded_students.append(self._create_student(row))
                    except ValueError as error:
                        skipped_rows.append(f"Warning: skipped line {line_number} of "
                                            f"'{filename}' (unexpected format: {error}).")
        except FileNotFoundError:
            print()
            print(f"Error: the file '{filename}' was not found. "
                  f"Please check the name and try again.")
            return False
        except csv.Error as error:
            print()
            print(f"Error: '{filename}' could not be read as a CSV file ({error}).")
            return False
        except OSError as error:
            print()
            print(f"Error: '{filename}' could not be opened ({error}).")
            return False

        # Replace the old data only after the whole file was read successfully
        self.students = loaded_students
        self.students_sorted_by_id = sorted(
            loaded_students, key=lambda student: student.student_id.upper()
        )
        self.csv_filename = filename
        self.csv_loaded = True

        if skipped_rows:
            print()
            print("\n".join(skipped_rows))
        print()
        print(f"Success! {len(self.students)} student record(s) loaded from '{filename}'.")
        return True

    def list_students(self):
        """Print every loaded student as a numbered, aligned table."""
        if not self.csv_loaded:
            print()
            print(self.NO_DATA_MESSAGE)
            return

        print()
        print("-" * self.TABLE_WIDTH)
        print(f"{'#':<5}{'Student ID':<12}{'Student Name':<22}{'Major':<24}{'GPA':<6}{'Credits'}")
        print("-" * self.TABLE_WIDTH)
        for row_number, student in enumerate(self.students, start=1):
            print(student.to_table_row(row_number))
        print("-" * self.TABLE_WIDTH)
        print(f"Total records: {len(self.students)}")

    def search_by_id(self, search_id):
        """Binary search for a student ID (case-insensitive); return the Student or None."""
        target_id = search_id.strip().upper()
        low = 0
        high = len(self.students_sorted_by_id) - 1

        while low <= high:                      # stop once the search range is empty
            middle = (low + high) // 2
            middle_id = self.students_sorted_by_id[middle].student_id.upper()

            if middle_id == target_id:
                return self.students_sorted_by_id[middle]
            if middle_id < target_id:
                low = middle + 1                # target is in the upper half
            else:
                high = middle - 1               # target is in the lower half

        return None

    def run(self):
        """Show the menu repeatedly and carry out each choice until the user exits."""
        self._print_banner()

        while True:
            self._print_menu()
            menu_choice = input("Enter your choice (1-4): ").strip()

            if menu_choice == "1":
                filename = input("Enter the CSV filename (e.g., students.csv): ").strip()
                self.load_csv(filename)
            elif menu_choice == "2":
                self.list_students()
            elif menu_choice == "3":
                self._search_and_report()
            elif menu_choice == "4":
                print()
                print("Thank you for using the Student Record Management System. Goodbye!")
                break
            else:
                print()
                print(f"'{menu_choice}' is not a valid option. Please enter 1, 2, 3, or 4.")

    # ----- helpers ---------------------------------------------------------

    def _search_and_report(self):
        """Ask for an ID, run search_by_id(), and print the result."""
        if not self.csv_loaded:
            print()
            print(self.NO_DATA_MESSAGE)
            return

        search_id = input("Enter the Student ID to search for: ").strip().upper()
        found_student = self.search_by_id(search_id)

        print()
        if found_student is None:
            print(f"No student found with ID '{search_id}'.")
        else:
            print("Student found!")
            print("-" * self.DETAIL_WIDTH)
            print(found_student)
            print("-" * self.DETAIL_WIDTH)

    def _find_missing_columns(self, fieldnames):
        """Return the required column names that the CSV header does not have."""
        present_columns = set(fieldnames or [])
        return [column for column in self.REQUIRED_COLUMNS if column not in present_columns]

    def _create_student(self, row):
        """Build a Student (or a GraduateStudent if the row has a thesis topic) from a CSV row."""
        fields = [row[column] for column in self.REQUIRED_COLUMNS]
        if None in fields:                      # DictReader fills short rows with None
            raise ValueError("the row has fewer than 5 fields")
        thesis_topic = (row.get(self.THESIS_COLUMN) or "").strip()
        if thesis_topic:
            return GraduateStudent(*fields, thesis_topic)
        return Student(*fields)

    def _print_banner(self):
        """Print the program title between two lines of '=' signs."""
        print("=" * self.BANNER_WIDTH)
        print("   Student Record Management System")
        print("=" * self.BANNER_WIDTH)

    def _print_menu(self):
        """Print the four numbered menu options."""
        print()
        print("Please select an option:")
        print("  1. Read CSV")
        print("  2. List CSV Contents")
        print("  3. Search for Student by ID")
        print("  4. Exit")
        print()


if __name__ == "__main__":
    roster = StudentRoster()
    roster.run()
