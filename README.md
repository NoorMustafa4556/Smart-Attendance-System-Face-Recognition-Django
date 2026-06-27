# 📸 Face Recognition Attendance System – Smart Biometric Attendance Platform

**Face Recognition Attendance System** is an automated, real-time student attendance management system built as a Final Year Project (FYP). It eliminates manual roll calls and proxy attendance by utilizing advanced **computer vision face biometrics** via a web application, backed by a robust **Django Web Portal & Admin Panel**.

When a student needs to mark their attendance, they enter their Roll Number and upload a live selfie — the system matches their face features against the cached profile picture in real-time, verifying identity and recording their attendance instantly.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white"/>
  <img src="https://img.shields.io/badge/Face_Recognition-FF6F61?style=for-the-badge&logo=opencv&logoColor=white"/>
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white"/>
  <img src="https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white"/>
</p>

---

## 📂 Repository Structure

```
Attendance-Management-System-using-Face-Recognition/
├── 📂 attendance/               → Django main project settings and configuration
├── 📂 face_recognition_app/     → core application module
│   ├── 📂 migrations/           → database schema migrations
│   ├── 📂 static/               → CSS, JS, and image assets
│   ├── 📂 templates/            → HTML pages (login, dashboard, camera, forms)
│   ├── 📄 admin.py              → django administration panel setups
│   ├── 📄 forms.py              → student and attendance form validations
│   ├── 📄 models.py             → Student database and Attendance record models
│   └── 📄 views.py              → face matching algorithms, dashboard statistics, CRUD
├── 📂 media/                    → user-uploaded student face photos & temporary files
├── 📂 scripts/                  → management script utilities
├── 📄 db.sqlite3                → SQLite database file
├── 📄 manage.py                 → Django standard command-line utility
├── 📄 requirements.txt          → python package requirements list
└── 📄 run.bat                   → click-and-run startup file for Windows
```

---

## ❓ Why Face Recognition Attendance?

Conventional paper-based registers or simple ID-card scanning systems are prone to **Proxy Attendance** (where a student marks attendance for their absent friend). This system provides biometric security by verifying the student's face before logging attendance, ensuring 100% authenticity. The face features are calculated once during registration and cached in the database, allowing subsequent verification to complete in milliseconds.

---

## 🌟 Key Features

### 📸 Student Portal & Verification
- **Webcam Integration** – Real-time JS-based camera interface that opens up directly on the web page to capture the student's selfie.
- **Biometric Matching** – Utilizes high-precision deep learning `face_recognition` library to analyze and match face landmarks with a safety tolerance limit of `0.5`.
- **Double-check Registration** – Students register their accounts with a face image, username, and password, which must be approved by the Admin before they can log in.
- **Personal Dashboard** – Students can track their attendance percentage, monthly calendars, and detailed check-in timestamps.
- **Duplicate Attendance Block** – Restricts students from marking attendance multiple times on the same day.

### 💻 Admin Panel & Analytics Dashboard
- **Interactive Overview** – Admin home lists stats for total students, today's presence, absences, and a 7-day attendance trend chart.
- **Student Management (CRUD)** – Full interface to view, search, edit, add, or delete students.
- **Smart Defaulter Highlight** – Automatically calculates attendance rates and highlights students who fall below the standard **75% threshold**.
- **Admin Manual Override** – Admin can manually toggle a student's daily attendance between 'Present' and 'Absent' using an AJAX dashboard button.
- **Registration Approval Queue** – Approvals page where admin can review pending registrations, verify uploaded photos, and approve/reject requests.
- **Bulk Group Attendance** – Admin can upload a class group photo; the system automatically detects, isolates, and matches every face present, marking attendance for multiple students simultaneously.
- **CSV Data Export** – Download the comprehensive attendance history with precise timestamps and location coordinates in one click.

---

## 🔄 System Workflow

```
[ Student Registration ]
         │
         ├──► Upload face_image & credentials
         ▼
[ Admin Approval Dashboard ]
         │
         ├──► Verify photo ──► Accept/Reject
         ▼
[ Save DB (Auto-Caching) ]
         │
         └──► Generate 128-dimensional face encoding vector
              (Serialized & Cached in Student Model)
```

### Attendance Verification Process
```
Student inputs Student ID (Roll No)
         │
         ▼
Webcam starts ──► Captures live selfie image
         │
         ▼
Compare live encoding against cached encoding in Database (Tolerance: 0.5)
         │
         ├─── [Match Successful] ──► Save record in Attendance model
         │                           (Optionally log GPS Coordinates)
         │
         └─── [Match Failed] ──────► Face verification failed warning
```

---

## 🛠️ Technology Stack

| Layer | Technology | Details |
|---|---|---|
| **Backend Framework** | Django (Python) | High-performance logic controls |
| **Biometric Vision** | face_recognition | 128-D face landmark extraction |
| **Matrix Processing** | NumPy | Face encoding array manipulation |
| **Image Handling** | Pillow | Profile photo uploads and processing |
| **Database** | SQLite | Serverless, portable SQL database |
| **Frontend Styling** | Bootstrap 5 | Responsive, premium UI theme |
| **Charts Engine** | Chart.js | Interactive 7-day attendance graphs |

---

## 🚀 Setup & Installation

### Prerequisite: Install Visual Studio C++ Build Tools
Before installing python requirements, your system must have the C++ compiler installed to compile the `dlib` library.
1. Download and run **Visual Studio Build Tools**.
2. Select **Desktop development with C++** and install.

### Installation Steps
1. **Clone the Repository**:
   ```bash
   git clone https://github.com/NoorMustafa4556/Smart-Attendance-System-Face-Recognition-Django.git
   cd Smart-Attendance-System-Face-Recognition-Django
   ```
2. **Recreate/Activate Virtual Environment**:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1   # For PowerShell
   # OR
   .\.venv\Scripts\activate.bat   # For Command Prompt (CMD)
   ```
4. **Install Requirements**:
   ```bash
   pip install -r requirements.txt
   ```
5. **Run Migrations**:
   ```bash
   python manage.py migrate
   ```
6. **Create Admin User**:
   ```bash
   python manage.py createsuperuser
   ```
7. **Start Server**:
   ```bash
   python manage.py runserver
   ```
   Open your browser and visit: `http://127.0.0.1:8000`

---

## ⚠️ Troubleshooting: Virtual Environment Path/Version Mismatch

If you copy the project to another computer, or if your local username changes, you might get an error when running `python` or `pip` from the virtual environment:

### Symptoms
* Command fails with `Exit Code 1`.
* Stderr output reports: `did not find executable at 'C:\Users\<old_username>\AppData\Local\Programs\Python\...'`
* The system cannot find the path specified.

### Root Cause
Virtual environments (`.venv`) contain hardcoded paths to the original Python interpreter (`pyvenv.cfg` and scripts). If the directory path or username changes, these paths break.

### The Fix (Recreating the Environment)
To resolve this issue cleanly, run these steps in your Command Prompt/PowerShell inside the project directory:

1. **Delete the broken virtual environment folder**:
   ```powershell
   Remove-Item -Recurse -Force .venv   # PowerShell
   # OR
   rmdir /s /q .venv                    # CMD
   ```

2. **Recreate the environment using your current system Python**:
   ```bash
   python -m venv .venv
   ```

3. **Re-activate the virtual environment**:
   ```bash
   .\.venv\Scripts\activate
   ```

4. **Install the dependencies again**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 👨💻 Developer

### Hi, I'm Noor Mustafa 👋🏻

A passionate **Flutter Developer** and **Django Developer** from **Bahawalpur, Pakistan**, specializing in building elegant, scalable, and high-performance cross-platform applications. With a strong understanding of UI/UX principles, state management, and API integration, I aim to deliver apps that are not only functional but also user-centric and visually compelling.

**What I Do:**
- 🧑🏻💻 **Flutter App Development** – Cross-platform apps for Android, iOS, and the web.
- 🔗 **API Integration** – RESTful APIs, JWT Auth, Django REST Framework.
- 🎨 **UI/UX Design** – Responsive, animated interfaces with modern design systems.
- 🐍 **Django Backend** – REST APIs, custom admin dashboards, signal-based automation.
- ⚙️ **State Management** – Provider, ChangeNotifier for clean, scalable architecture.

<p align="left">
  <img src="https://img.shields.io/badge/Dart-0175C2?style=for-the-badge&logo=dart&logoColor=white"/>
  <img src="https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white"/>
  <img src="https://img.shields.io/badge/Firebase-FFCA28?style=for-the-badge&logo=firebase&logoColor=black"/>
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white"/>
  <img src="https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white"/>
</p>

**📫 Let's Connect:**

<p align="left">
  <a href="https://www.linkedin.com/in/noormustafa4556/" target="_blank">
    <img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/linked-in-alt.svg" alt="LinkedIn" height="30" width="40"/>
  </a>
  <a href="https://github.com/NoorMustafa4556" target="_blank">
    <img src="https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white" alt="GitHub" height="30"/>
  </a>
  <a href="https://www.facebook.com/NoorMustafa4556" target="_blank">
    <img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/facebook.svg" alt="Facebook" height="30" width="40"/>
  </a>
  <a href="https://instagram.com/noormustafa4556" target="_blank">
    <img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/instagram.svg" alt="Instagram" height="30" width="40"/>
  </a>
  <a href="https://wa.me/923087655076" target="_blank">
    <img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/whatsapp.svg" alt="WhatsApp" height="30" width="40"/>
  </a>
  <a href="https://x.com/NoorMustafa4556" target="_blank">
    <img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/twitter.svg" alt="X / Twitter" height="30" width="40"/>
  </a>
</p>

📍 **Location:** Bahawalpur, Punjab, Pakistan
