# 🔐 Secure Time Capsule System

A full-stack Secure Time Capsule application built using **FastAPI**, **PostgreSQL**, and **JavaScript**.

Users can create encrypted time capsules that unlock in the future, upload media (images/videos), set reminder alarms, and receive automated email notifications via a background scheduler.

---

## 🚀 Features

### 🔐 Authentication & Security
- JWT-based Login & Registration
- Password hashing
- OTP verification system
- Auth-protected media streaming
- Encrypted capsule content storage

### ⏳ Time Capsule System
- Create time-locked capsules
- Unlock automatically based on date/time
- View opened capsules anytime
- Media support (Images & Videos)
- Secure streaming (no public media access)

### 🔔 Reminder & Alarm System
- Set custom reminders
- Daily / Weekly / Monthly recurrence
- Snooze functionality
- Background scheduler (APScheduler)
- Email alerts for:
  - Reminder notifications
  - Capsule unlocking soon
  - Capsule opened

### 📬 Notification System
- In-app notifications
- Email notifications
- Optional SMS support (if configured)

---

## 🏗 Tech Stack

### Backend
- FastAPI
- PostgreSQL
- SQLAlchemy
- APScheduler
- JWT Authentication

### Frontend
- HTML
- CSS
- JavaScript

---

## 🧠 How It Works

1. User registers & logs in
2. Creates a capsule with unlock date
3. Optionally sets reminder alarm
4. Background scheduler checks:
   - Due reminders
   - Capsules unlocking soon
5. Email notification is sent
6. Capsule unlocks & media becomes accessible

