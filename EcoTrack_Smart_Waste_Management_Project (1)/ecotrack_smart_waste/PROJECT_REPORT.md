# PROJECT REPORT
## EcoTrack – Smart Waste Management System

### 1. Abstract
EcoTrack is a web-based waste complaint and collection tracking application developed using Python Flask and SQLite. Citizens can register, submit garbage-related complaints with location and optional photographs, and track the progress using a unique tracking code. Administrators can review reports, assign workers, update complaint statuses and monitor summary statistics.

### 2. Problem definition
Traditional waste complaint processes may rely on phone calls or in-person reports. Citizens may not receive clear updates, and authorities may find it difficult to organize and monitor complaints. EcoTrack centralizes reports and their progress in one application.

### 3. Objectives
- Provide a simple digital channel for reporting waste issues.
- Store complaint details in a structured database.
- Generate a unique tracking code for each complaint.
- Allow citizens to check complaint progress.
- Help administrators assign work and update statuses.
- Show basic operational statistics.

### 4. Scope
The prototype supports citizen accounts, complaint creation, photo upload, tracking, an administrator dashboard and worker assignment by name. It is designed for a local academic demonstration. Real deployment would require stronger security, verified municipal workflows, backups, privacy controls and hosting.

### 5. Technologies
- Python: application logic
- Flask: web framework and routing
- SQLite: relational database
- HTML: page structure
- CSS: styling
- Werkzeug: password hashing and safe upload filename handling

### 6. Modules
1. Authentication: registration, login and logout.
2. Complaint reporting: title, description, waste category, location, priority and optional photo.
3. Tracking: lookup using unique ECO tracking code.
4. Citizen history: list of complaints submitted by the logged-in user.
5. Administration: review all reports, assign a worker, add an administrative note and change status.
6. Dashboard: total, pending, active and resolved complaint counts.

### 7. Database design
`users` stores citizen and administrator accounts. `complaints` stores each reported waste issue. One user can create many complaints; each complaint belongs to exactly one user. The relationship is one-to-many.

### 8. Functional requirements
- A visitor can create a citizen account and log in.
- An authenticated citizen can submit a complaint.
- The system generates a unique tracking code.
- A citizen can see their own reports and publicly track a code.
- An administrator can view all complaints and update their status and assignment.

### 9. Non-functional requirements
- Simple browser-based interface.
- Passwords stored as hashes, not plain text.
- Database relationships protected with foreign keys.
- Upload file extension allowlist and 4 MB request limit.
- Clear validation and feedback messages.

### 10. Testing plan
| Test | Input/action | Expected result |
|---|---|---|
| Registration | New name/email/password | Account created |
| Duplicate registration | Existing email | Error message |
| Login | Correct credentials | User signed in |
| Complaint | Valid report details | ECO tracking code created |
| Invalid upload | Unsupported extension | Upload rejected |
| Tracking | Existing tracking code | Complaint status displayed |
| Admin update | Valid status and worker | Complaint updated |
| Access control | Citizen opens `/admin` | Access denied |

### 11. Limitations
- Worker assignment is stored as a name; there is no separate worker login.
- No live GPS, route optimization, SMS or email notification.
- Dashboard analytics are basic counts.
- Photo validation is extension-based in this learning prototype.
- SQLite and Flask development server are intended for local demonstration.

### 12. Future enhancements
- Map-based location selection and collection routes.
- Dedicated worker accounts and mobile-friendly worker view.
- Email/SMS updates.
- Image-based waste category detection using machine learning.
- Bin fill-level sensors and IoT integration.
- Charts for ward-wise complaint trends.
- Deployment with production database and secure configuration.

### 13. Conclusion
EcoTrack demonstrates how a Python web application can help digitize waste complaint reporting and tracking. It connects citizens and administrators through a common database and provides a foundation for more advanced smart-city services.

### 14. Viva preparation
1. **What is Flask?** A lightweight Python web framework used to build web applications.
2. **Why did you use SQLite?** It is lightweight, file-based and suitable for a small academic prototype.
3. **What is CRUD?** Create, Read, Update and Delete operations on data.
4. **What is a primary key?** A column that uniquely identifies each database row.
5. **What is a foreign key?** A field that references a key in another table and maintains a relationship.
6. **Why hash passwords?** To avoid storing readable passwords in the database.
7. **What is a session?** Server-side state used to remember a logged-in user across requests.
8. **What is a route in Flask?** A URL rule connected to a Python view function.
9. **What is the tracking code used for?** It lets a citizen find a complaint and its latest status.
10. **What is the relationship between users and complaints?** One-to-many: one user may submit many complaints.
11. **What is the role of an administrator?** Review complaints, assign workers and update statuses.
12. **What is the difference between GET and POST?** GET requests data; POST submits data to the server.
13. **What is a template?** An HTML file rendered by Flask, optionally with dynamic values.
14. **What is input validation?** Checking user input before processing or storing it.
15. **What would you improve next?** Add map integration, worker accounts, notifications and collection analytics.

### 15. How to explain the project in a viva
“EcoTrack is a Python Flask-based Smart Waste Management System. Citizens can register and report garbage problems with a location and optional image. The system generates a unique tracking ID. Administrators can view complaints, assign cleaning workers and update the status. SQLite stores users and complaints. The main purpose is to make waste complaint handling more transparent and organized.”
