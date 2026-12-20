"""Core logic for the Student Result Manager (no UI code here)."""

SUBJECTS = ["Math", "English", "Science", "Urdu", "Computer"]
MAX_MARKS = 100
PASS_PERCENTAGE = 40


def get_total(marks):
    return sum(marks.values())


def get_percentage(marks):
    if not marks:
        return 0.0
    return get_total(marks) / (len(marks) * MAX_MARKS) * 100


def get_grade(percentage):
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    if percentage >= 50:
        return "D"
    if percentage >= PASS_PERCENTAGE:
        return "E"
    return "F"


def is_pass(marks):
    """A student passes if overall percentage is enough and no subject is failed."""
    if get_percentage(marks) < PASS_PERCENTAGE:
        return False
    return all(m >= PASS_PERCENTAGE for m in marks.values())


def find_student(students, roll_no):
    for student in students:
        if student["roll_no"] == roll_no:
            return student
    return None


def add_student(students, roll_no, name, marks):
    roll_no = roll_no.strip()
    name = name.strip()
    if not roll_no or not name:
        raise ValueError("Roll number and name are required.")
    if find_student(students, roll_no):
        raise ValueError(f"Roll number {roll_no} already exists.")
    students.append({"roll_no": roll_no, "name": name, "marks": marks})
    return students


def update_student(students, roll_no, name, marks):
    student = find_student(students, roll_no)
    if student is None:
        raise ValueError("Student not found.")
    if not name.strip():
        raise ValueError("Name is required.")
    student["name"] = name.strip()
    student["marks"] = marks
    return students


def delete_student(students, roll_no):
    student = find_student(students, roll_no)
    if student is None:
        raise ValueError("Student not found.")
    students.remove(student)
    return students


def get_topper(students):
    if not students:
        return None
    return max(students, key=lambda s: get_total(s["marks"]))


def class_average(students):
    if not students:
        return 0.0
    return sum(get_percentage(s["marks"]) for s in students) / len(students)


def pass_rate(students):
    if not students:
        return 0.0
    passed = sum(1 for s in students if is_pass(s["marks"]))
    return passed / len(students) * 100


def grade_distribution(students):
    order = ["A+", "A", "B", "C", "D", "E", "F"]
    counts = {g: 0 for g in order}
    for s in students:
        counts[get_grade(get_percentage(s["marks"]))] += 1
    return counts