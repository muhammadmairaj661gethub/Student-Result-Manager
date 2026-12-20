# Student Result Manager

A small Python + Streamlit app to manage student marks, totals, percentages, grades, ranks and class stats. Data is saved in `data/students.json`.

## Project structure

```
student_result_manager/
├── app.py            # Streamlit UI
├── logic.py          # grades, totals, topper, add/update/delete
├── storage.py        # load/save JSON file
├── requirements.txt  # dependencies
├── README.md
├── .gitignore
└── data/
    └── students.json # created automatically when you add a student
```

## Setup (Windows)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Setup (macOS / Linux)

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Stop it with Ctrl+C, and leave the venv with `deactivate`.

## Customize

Edit `SUBJECTS`, `MAX_MARKS` and `PASS_PERCENTAGE` at the top of `logic.py`.