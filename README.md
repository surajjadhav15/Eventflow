# EventFlow – Event Ticket Booking Platform

EventFlow is a full-stack event ticket booking application that allows users to browse events, search and filter available events, book tickets, and manage their bookings. Administrators can create, update, and delete events.

## Features

### User Features
- User registration and login.
- JWT-based authentication.
- Browse available events.
- Search and filter events by name, venue, category, date, and price.
- Book multiple tickets.
- View personal bookings.
- Cancel eligible bookings.

### Administrator Features
- Protected administrator access.
- Create new events.
- Update existing events.
- Delete events.
- Manage event information and available seats.

### Booking Rules
- Ticket quantity must be at least one.
- Booking cannot exceed available seats.
- Past events cannot be booked.
- Booking totals are calculated using the ticket price at booking time.
- Cancelling a booking restores the available seats.
- Users can only manage their own bookings.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Authentication | JWT |
| Password hashing | Argon2 |
| Backend testing | Pytest |
| Version control | Git, GitHub |

## Project Structure

```text
Eventflow/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── repositories/
│   ├── migrations/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── docs/
├── prompts/
├── screenshots/
├── reports/
├── compose.yaml
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.10+
- Node.js and npm
- Docker Desktop
- Git

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/surajjadhav15/Eventflow.git
cd Eventflow
```

### 2. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure the PostgreSQL password and JWT secret key. Do not commit your `.env` file.

### 3. Start PostgreSQL

```bash
docker compose up -d db
```

The database is configured to use port `5433` on the host.

### 4. Set up the backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run database migrations:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

API documentation: `http://127.0.0.1:8000/docs`

### 5. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

### 6. Production build

```bash
npm run build
```

## Running Backend Tests

From the backend directory:

```powershell
$env:PYTHONPATH = (Get-Location).Path
pytest -v
```

Test execution should be completed successfully before treating the test suite as verified.

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| GET | `/api/v1/auth/me` | Current user |
| GET | `/api/v1/events` | Browse and filter events |
| POST | `/api/v1/events` | Create event (admin) |
| PUT | `/api/v1/events/{event_id}` | Update event (admin) |
| DELETE | `/api/v1/events/{event_id}` | Delete event (admin) |
| POST | `/api/v1/bookings` | Book tickets |
| GET | `/api/v1/bookings` | View personal bookings |
| POST | `/api/v1/bookings/{booking_id}/cancel` | Cancel booking |

Protected endpoints require a valid Bearer access token.

## Developer

Developed as a full-stack event ticket booking project.

GitHub: https://github.com/surajjadhav15/Eventflow
