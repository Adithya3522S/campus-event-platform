# Event Management System

Hey there! This is the Event Management System I built for managing college events. It’s got a backend server, a student app, and an admin portal. Students can check out events, sign up, check in, and give feedback. Admins can create events and pull reports to see what’s popular or who’s showing up most. Here’s the lowdown on getting it running.

## What It Does

- **Student App** (React Native):
  - See events for your college.
  - Register or check in to events.
  - Drop a rating (1–5) for events you attended.
- **Admin Portal** (React):
  - Create new events with a title, type, date, and college ID.
  - Check reports: event popularity, student participation, or top 3 active students.
- **Backend** (Flask):
  - Runs the API and stores everything in a SQLite database (`events.db`).

## What You Need

- Python 3.8 or higher (for the backend).
- Node.js 16 or higher (for both apps).
- Expo CLI for the student app (`npm install -g expo-cli`).
- SQLite3 (comes with Python, so you’re probably good).
- A computer on the same network for testing (IP: `192.168.29.36`).

## Setup

Here’s how to get everything up and running. I’ve tested this on a local network, but you might need to tweak IPs or ports.

### 1. Backend

1. Go to the backend folder:

   ```bash
   cd backend
   ```
2. Install Python stuff:

   ```bash
   pip install -r requirements.txt
   ```
3. Start the Flask server:

   ```bash
   python app.py
   ```

   It should run on `http://192.168.29.36:5000`. If port 5000’s taken, edit `app.py` to use something like 5001 and update `API_BASE` in both `App.js` files.

### 2. Student App

1. Go to the student app folder:

   ```bash
   cd student-app
   ```
2. Install Node dependencies:

   ```bash
   npm install
   ```
3. Fire up Expo:

   ```bash
   npx expo start
   ```
   - On your phone, scan the QR code with Expo Go (iOS/Android).
   - Or open `http://localhost:8081` in a browser for web mode.
   - If you’re on a phone and it can’t connect to the backend, try a tunnel:

     ```bash
     npx expo start --tunnel
     ```

     Then update `API_BASE` in `student-app/App.js` and add the tunnel URL to CORS in `backend/app.py`.

### 3. Admin Portal

1. Go to the admin portal folder:

   ```bash
   cd admin-portal
   ```
2. Install Node dependencies:

   ```bash
   npm install
   ```
3. Start the React app:

   ```bash
   npm start
   ```

   It’ll open at `http://192.168.29.36:3000` in your browser.

### 4. Database

The backend creates `events.db` automatically with tables for events, registrations, feedback, and users. To add some test data:

```bash
sqlite3 backend/events.db
INSERT INTO users (college_id, name) VALUES (1, 'Student 1');
INSERT INTO users (college_id, name) VALUES (1, 'Student 2');
INSERT INTO events (title, type, date, college_id) VALUES ('Test Event', 'workshop', '2025-09-10', 1);
```

## How to Use It

- **Student App**:
  - Punch in your `college_id` (like 1) and `user_id` (like 1).
  - See events for your college.
  - Enter an event ID to register, check in, or give a rating (1–5).
- **Admin Portal**:
  - Fill out the form to create an event (title, type like ‘workshop’, date like ‘2025-09-10’, college ID).
  - Enter a college ID and hit the buttons to see reports on event popularity, student participation, or top 3 students.
- **Backend**:
  - Handles all the API calls and saves data to `events.db`.

## API Endpoints

Here’s what the backend does:

- `GET /events?college_id=<id>`: Get events for a college.
- `POST /events`: Create an event (send `{title, type, date, college_id}`).
- `POST /events/<event_id>/register`: Register a user (`{user_id}`).
- `POST /events/<event_id>/checkin`: Check in a user (`{user_id}`).
- `POST /events/<event_id>/feedback`: Submit a rating (`{user_id, rating}`).
- `GET /reports/popularity?college_id=<id>`: Event popularity (sorted by registrations).
- `GET /reports/student-participation?college_id=<id>`: Student attendance and feedback counts.
- `GET /reports/top-students?college_id=<id>`: Top 3 students by attendance.
- `GET /reports/by-type?college_id=<id>&type=<type>`: Events filtered by type.

## If Something Breaks

- **“Network Error”**:
  - Make sure `app.py` is running (`http://192.168.29.36:5000`).
  - Test it: `curl http://192.168.29.36:5000/events?college_id=1`.
  - Check if port 5000 is open: `netstat -an | find "5000"`. Switch to 5001 if needed.
  - For phones, try `npx expo start --tunnel`.
- **Database Problems**:
  - Check data: `sqlite3 backend/events.db "SELECT * FROM events;"`.
  - If tables are messed up, drop and recreate:

    ```bash
    sqlite3 backend/events.db "DROP TABLE registrations;"
    ```

    Restart `app.py`.
- **CORS Issues**:
  - Edit `app.py` to allow all origins (temporary):

    ```python
    CORS(app, resources={r"/*": {"origins": ["*"]}})
    ```

## Folder Structure

```
event-management/
├── backend/
│   ├── app.py
│   ├── events.db
│   ├── requirements.txt
├── student-app/
│   ├── App.js
│   ├── package.json
├── admin-portal/
│   ├── src/
│   │   ├── App.js
│   │   ├── App.css
│   ├── package.json
├── README.md
├── DesignDocument.md
```