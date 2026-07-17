# RoadWatch (Flask)
Simple web app to report roadside issues and track progress. Includes user and admin roles.

## Quick Start

```bash
cd road_issue_app
python -m venv .venv
# Activate: Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

# Run
python app.py
```

- App runs at http://127.0.0.1:5000/
- Default admin credentials: **admin / admin123**
- Uploaded images are stored in `static/uploads/`
- Database is SQLite in `instance/road_issues.db`
```
