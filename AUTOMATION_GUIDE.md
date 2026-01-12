# Automation & Usage Guide

## 🚀 "Automate All" - One-Click Start

To run the entire system (Backend API + Frontend Dashboard + Data Generation) automatically, simply run:

### **`start_all.bat`** (Windows)
Double-click this file in your project folder.

**What it does:**
1.  **Checks environment**: Ensures Node.js and Python are ready.
2.  **Installs Dependencies**: Runs `npm install` and `pip install ...`.
3.  **Generates Data**: Checks for CSV files in `public/data/`. If missing, runs `generateData.js` to create fresh seed data.
4.  **Launches Backend**: Starts the Python Flask server (Port 5000).
5.  **Launches Frontend**: Starts the React Vite server (Port 5173) and opens your browser.

---

## 🛠 Features Implemented

### 1. **Data Entry Automation**
   - **Admin Section**: When you add a task or data in the Admin panel, it sends a **POST** request to the Python backend.
   - **Backend Handling**: The backend now writes this data directly to `work_orders.csv` and `sales_orders.csv`. This means your data entry is **persistent** and automated.

### 2. **Complete UI Overhaul**
   - **Login & Signup**: New pages created (`/login`, `/signup`).
   - **Sidebar**: Fully responsive, containing all requested links (Dashboard, Messages, Users, Admin).
   - **Dashboard**: Modern "Slate/Blue" theme with Welcome Banner, Monthly Sales Chart, and Share Price visualization.
   - **Chat Room**: Professional messaging interface with avatars and toolbars.

### 3. **Roles & Security**
   - **Role Toggle**: Switch between 'User' and 'Admin' instantly in the top-right corner.
   - **Admin Access**: Only Admins can see the "Deadlines" and "Data Entry" sections.

---

## 📂 File Structure Highlights

- **`backend_api.py`**: The brain. Handles API requests and file I/O.
- **`src/context/DataContext.jsx`**: The central nervous system. Manages state and talks to the backend.
- **`src/pages/`**: All the visual views (Dashboard, Admin, Chat, etc.).
- **`public/data/`**: Where your automation saves CSV files.

## ⚠️ Troubleshooting

- **Port in Use?**: If 5000 or 5173 are taken, close other terminal windows.
- **Backend Error?**: Ensure you have Python installed and added to PATH.
- **Empty Tables?**: Run `node generateData.js` manually to reset data.

**System is ready. Run `start_all.bat` to begin.**
