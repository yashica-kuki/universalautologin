# ⚡ AutoLogin

> **A next-generation desktop automation tool that turns boring login sequences into an immersive experience.**

AutoLogin is a secure, Python-based automation manager. It handles your credentials, Two-Factor Authentication (TOTP), and browser sessions automatically. 

While the backend performs the secure login, you are treated to a **"Scale of the Universe" 3D visualization**. Once authentication is secure, the visible browser launches instantly, fully logged in.

---

## ✨ Key Features

* **🚀 Smart Auto-Detection** Automatically detects login fields (Username, Password, Submit buttons) when you save a new site—no manual HTML inspection required.
* **🌌 Immersive Loader** Features a synchronized, 3D "Scale of the Universe" animation (Proton → Galaxy) that runs while the headless browser authenticates in the background.
* **🔐 Built-in 2FA/TOTP** Integrated support for Time-based One-Time Passwords. Just provide your secret key, and the bot handles the OTP code.
* **🧠 Seamless Session Handoff** Logs in headlessly (invisible) and transfers the active session state (cookies/local storage) to a visible browser instantly.
* **🎨 Sleek UI** A modern, dark-themed interface built with `CustomTkinter` and Glassmorphism aesthetics.
* **⏰ Scheduler** Schedule automatic browser launches for specific times of the day.

---

## 🛠️ Installation

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Install Dependencies
Run the following command to install the required Python libraries:

```bash
pip install customtkinter playwright pywebview pyotp
