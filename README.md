# Campusly — Student Management Frontend

A React + CSS dashboard for the existing FastAPI Student Management API.

## Features

- Dashboard statistics based on live student records
- Student directory with search, class filter, and sorting
- Add, view, edit, and delete student records
- API tools for individual student lookups, partial updates, and course enrollment queries
- CSV export
- Responsive layout
- Loading, empty, error, and success states

## Requirements

- Node.js (LTS recommended)
- Your FastAPI backend running on `http://127.0.0.1:8000`
- The FastAPI backend initialized from `main.py` (it creates `school.db` and the `students` table)

## Run the backend

From the folder containing your FastAPI `main.py`, activate your virtual environment and run:

```bash
uvicorn main:app --reload
```

## Run the frontend

Open a second terminal in this frontend folder:

```bash
npm install
npm run dev
```

Vite will print a local URL, usually `http://localhost:5173`. Open it in your browser.

To use the responsive frontend from a phone on the same trusted Wi-Fi network, run `npm run dev:network` instead and open the `Network` URL Vite prints. The Vite proxy still connects to the API on the laptop, so the backend does not need to be exposed separately. The development API has no authentication; only use this on a trusted network and stop the server when finished.

## API connection

The frontend calls `/api/students`. The Vite development proxy forwards those requests to:

`http://127.0.0.1:8000/students`

This avoids needing to add CORS middleware while using Vite's development server.

If your FastAPI server uses a different port, change the `target` in `vite.config.js`.

## Important: expected API response shape

The current backend returns SQLite rows as arrays:

```json
[1, "Aanya Sharma", 16, "11-A", "aanya@example.com"]
```

The frontend maps those arrays into student objects. It also accepts object responses.

The frontend exposes these backend endpoints:

- `GET /students`
- `POST /students`
- `GET /students/{student_id}`
- `PUT /students/{student_id}`
- `DELETE /students/{student_id}`
- `POST /courses?student_id=...&course_id=...`
- `GET /students/{student_id}/courses`
- `GET /courses/{course_id}/students`

## Notes

- The add form sends `student_id`, `name`, `age`, `Class`, and `email`.
- The edit form sends the editable student fields to the existing PUT endpoint.
- The UI does not require any changes to your current API code.
- Course operations are sent to the API directly. The current `main.py` references a `courses` table but does not create it, so those operations may fail until the database has that table.
