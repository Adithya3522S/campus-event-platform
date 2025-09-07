# Design Document: Event Management System

## Introduction
This document outlines the design and development process for the Event Management System, built with a Flask backend, React Native student app, and React admin portal. The project was developed with AI assistance (Grok, created by xAI) to brainstorm requirements, troubleshoot issues, and refine functionality.

## Brainstorming with AI
The development process leveraged AI to iteratively design and troubleshoot the system. Key brainstorming sessions included:

1. **Initial Requirements**:
   - **Objective**: Create a system for students to register for events and admins to manage events and view reports.
   - **AI Input**: Suggested a REST API with SQLite for simplicity, a React Native app for cross-platform student access, and a React web portal for admins.
   - **Outcome**: Defined core features: event listing, registration, check-in, feedback (student app); event creation, popularity, participation, and top student reports (admin portal).

2. **Database Schema**:
   - **AI Input**: Proposed tables: `events` (id, title, type, date, college_id, cancelled, regs), `registrations` (event_id, user_id, registered_at, checked_in), `feedback` (event_id, user_id, rating), `users` (id, college_id, name).
   - **Outcome**: Adopted SQLite for lightweight storage, with foreign key constraints and a `checked_in` field added later to track attendance.

3. **API Design**:
   - **AI Input**: Recommended REST endpoints for CRUD operations and reports, with JSON payloads and standard HTTP status codes (200, 201, 400, 404, 415).
   - **Outcome**: Implemented endpoints like `POST /events`, `POST /events/<id>/register`, `GET /reports/popularity`.

4. **Frontend Design**:
   - **AI Input**: Suggested React Native for the student app (using Expo for easy deployment) and React for the admin portal with Tailwind CSS (later simplified to basic CSS).
   - **Outcome**: Student app uses `FlatList` for events and `TextInput` for inputs; admin portal uses controlled inputs and lists for reports.

5. **Troubleshooting**:
   - **Issue**: Student app `415 Unsupported Media Type` error.
     - **AI Input**: Identified unnecessary `Content-Type` checks for `GET` requests in Flask. Suggested removing checks for `GET` and ensuring `application/json` for `POST`.
     - **Outcome**: Updated `app.py` to fix `GET /events` and added headers in student app’s Axios requests.
   - **Issue**: Admin portal network errors and missing report updates.
     - **AI Input**: Suggested checking backend availability, CORS, and database updates. Proposed adding `checked_in` and `feedback_submitted` to reports.
     - **Outcome**: Added `checked_in` column, updated report queries, and enhanced error handling in admin portal.

## Design Decisions
1. **Backend**:
   - **Flask + SQLite**: Chosen for simplicity and rapid development. SQLite avoids external database setup.
   - **CORS**: Configured to allow specific origins (`http://192.168.29.36:3000`, `exp://192.168.29.36:8081`) to secure API access.
   - **Error Handling**: Returns standard HTTP codes (e.g., 415 for invalid `Content-Type`, 404 for missing events).

2. **Student App**:
   - **React Native + Expo**: Enables cross-platform deployment and easy testing via QR code or web preview.
   - **Axios**: Used for API requests with explicit `Content-Type` headers to avoid errors.
   - **Error Messages**: Detailed network error messages guide users to check backend or use Expo tunnels.

3. **Admin Portal**:
   - **React**: Chosen for web-based admin access, with simple CSS for styling.
   - **Reports**: Display `regs`, `events_attended`, and `feedback_submitted` to track student activity.
   - **Refresh Mechanism**: Separate buttons for each report to ensure fresh data.

4. **Database**:
   - **Schema Evolution**: Added `checked_in` to `registrations` to track attendance, ensuring reports reflect actual participation.
   - **Data Integrity**: Foreign keys and constraints (e.g., `rating` between 1–5) ensure consistency.

## Challenges and Solutions
- **Challenge**: Network errors in student app and admin portal.
  - **Solution**: Added detailed error logging, suggested Expo tunnels, and verified backend accessibility.
- **Challenge**: Student actions not updating in admin reports.
  - **Solution**: Added `checked_in` column and `feedback_submitted` count, ensured database commits, and refreshed reports on fetch.
- **Challenge**: `415` errors on `GET` requests.
  - **Solution**: Removed `Content-Type` checks for `GET` in `app.py` and set `Content-Type: undefined` in Axios `GET` requests.

## Future Improvements
- Add authentication to secure user and admin access.
- Implement real-time report updates using WebSockets.
- Add charts (e.g., Chart.js) to visualize report data.
- Support event cancellation and notifications in the student app.

## Conclusion
AI-assisted brainstorming streamlined the design process by suggesting architectures, debugging errors, and refining features. The system is now fully functional, with student actions correctly reflected in admin reports, and robust error handling for network issues.