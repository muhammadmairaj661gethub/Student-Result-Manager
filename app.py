"""Student Result Manager - Streamlit UI.

Run with:  streamlit run app.py
"""

import pandas as pd
import streamlit as st

import logic
from storage import load_students, save_students

st.set_page_config(page_title="Student Result Manager", page_icon="🎓", layout="wide")


# ---------- helpers ----------
def build_dataframe(students):
    """Turn the student list into a table with total, percentage, grade, rank."""
    rows = []
    for s in students:
        marks = s["marks"]
        pct = logic.get_percentage(marks)
        row = {"Roll No": s["roll_no"], "Name": s["name"]}
        for subject in logic.SUBJECTS:
            row[subject] = marks.get(subject, 0)
        row["Total"] = logic.get_total(marks)
        row["Percentage"] = round(pct, 2)
        row["Grade"] = logic.get_grade(pct)
        row["Result"] = "Pass" if logic.is_pass(marks) else "Fail"
        rows.append(row)

    df = pd.DataFrame(rows)
    if not df.empty:
        df["Rank"] = df["Total"].rank(method="min", ascending=False).astype(int)
        df = df.sort_values("Rank").reset_index(drop=True)
    return df


def marks_inputs(prefix, defaults=None):
    """Draw one number input per subject and return a marks dict."""
    marks = {}
    cols = st.columns(len(logic.SUBJECTS))
    for col, subject in zip(cols, logic.SUBJECTS):
        start = defaults.get(subject, 0) if defaults else 0
        marks[subject] = col.number_input(
            subject,
            min_value=0,
            max_value=logic.MAX_MARKS,
            value=int(start),
            step=1,
            key=f"{prefix}_{subject}",
        )
    return marks


# ---------- load data ----------
students = load_students()

st.title("🎓 Student Result Manager")
st.caption("Add students, enter marks, and get totals, grades, ranks and class stats.")

page = st.sidebar.radio(
    "Menu",
    ["Add Student", "All Results", "Update / Delete", "Class Summary"],
)

# ---------- Add Student ----------
if page == "Add Student":
    st.subheader("Add a new student")
    with st.form("add_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        roll_no = c1.text_input("Roll No")
        name = c2.text_input("Student Name")
        st.write(f"Marks (out of {logic.MAX_MARKS})")
        marks = marks_inputs("add")
        submitted = st.form_submit_button("Save Student")

    if submitted:
        try:
            logic.add_student(students, roll_no, name, marks)
            save_students(students)
            pct = logic.get_percentage(marks)
            st.success(
                f"Saved {name.strip()} - {pct:.2f}% (Grade {logic.get_grade(pct)})"
            )
        except ValueError as err:
            st.error(str(err))

# ---------- All Results ----------
elif page == "All Results":
    st.subheader("All student results")
    if not students:
        st.info("No students yet. Add one from the menu.")
    else:
        df = build_dataframe(students)
        search = st.text_input("Search by name or roll no")
        if search:
            mask = df["Name"].str.contains(search, case=False) | df[
                "Roll No"
            ].str.contains(search, case=False)
            df = df[mask]
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download as CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="results.csv",
            mime="text/csv",
        )

# ---------- Update / Delete ----------
elif page == "Update / Delete":
    st.subheader("Update or delete a student")
    if not students:
        st.info("No students yet.")
    else:
        options = {f"{s['roll_no']} - {s['name']}": s["roll_no"] for s in students}
        choice = st.selectbox("Select student", list(options.keys()))
        selected = logic.find_student(students, options[choice])

        st.markdown("**Update**")
        new_name = st.text_input(
            "Student Name", value=selected["name"], key=f"name_{selected['roll_no']}"
        )
        new_marks = marks_inputs(f"upd_{selected['roll_no']}", selected["marks"])
        if st.button("Update Student"):
            try:
                logic.update_student(students, selected["roll_no"], new_name, new_marks)
                save_students(students)
                st.success("Student updated.")
            except ValueError as err:
                st.error(str(err))

        st.divider()
        st.markdown("**Delete**")
        confirm = st.checkbox("Yes, I want to delete this student")
        if st.button("Delete Student", type="primary", disabled=not confirm):
            try:
                logic.delete_student(students, selected["roll_no"])
                save_students(students)
                st.success("Student deleted. Refresh the page to update the list.")
                st.rerun()
            except ValueError as err:
                st.error(str(err))

# ---------- Class Summary ----------
elif page == "Class Summary":
    st.subheader("Class summary")
    if not students:
        st.info("No students yet.")
    else:
        topper = logic.get_topper(students)
        topper_pct = logic.get_percentage(topper["marks"])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Students", len(students))
        m2.metric("Class Average", f"{logic.class_average(students):.2f}%")
        m3.metric("Pass Rate", f"{logic.pass_rate(students):.1f}%")
        m4.metric("Topper", topper["name"], f"{topper_pct:.2f}%")

        st.markdown("**Grade distribution**")
        dist = logic.grade_distribution(students)
        st.bar_chart(pd.Series(dist, name="Students"))

        st.markdown("**Subject-wise average**")
        df = build_dataframe(students)
        st.bar_chart(df[logic.SUBJECTS].mean())