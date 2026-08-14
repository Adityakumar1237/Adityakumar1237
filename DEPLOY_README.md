# ThreatVision - Single Web Application Deployment Guide

This project has been fully converted into a **Single Page Web Application**. The entire security dashboard—including the loader, login/register system, threat analysis engine, file hash calculator, activity logger, quarantine sandbox vault, and PDF report generator—runs completely in the web browser.

You can host it on **Vercel** or run it locally without installing any Python libraries or dependencies!

---

## 🌐 Part 1: How to Deploy to Vercel

Vercel will build and host your Web App for free. Follow these steps:

1. **Push your code to a Git repository** (GitHub, GitLab, or Bitbucket).
2. Go to [vercel.com](https://vercel.com/) and log into your account.
3. Click **Add New** -> **Project** and import your Git repository.
4. **Configure Root Directory (CRITICAL STEP)**:
   - On the configuration screen, locate the **Root Directory** field.
   - Click **Edit** and select the **`landing`** directory.
   - *This tells Vercel to host the code inside the `landing` folder as the website, keeping your project files and backups private.*
5. Click **Deploy**. Vercel will launch your security dashboard in seconds and give you a public URL!

---

## 🖥️ Part 2: How to Run Locally

You can preview or run the entire web application locally on your computer:

### Method A: Direct Double-Click (Easiest)
1. Navigate to the **`landing`** directory.
2. Double-click **`index.html`** to open it immediately in any web browser.
3. The app will run fully with all animations, file scanning, user registration, and analytics working.

### Method B: Local Python Web Server (Simulates Production)
1. Open a command prompt/terminal in the `landing` directory:
   ```bash
   cd "C:\Users\DELL\Downloads\project btech new\project btech new\landing"
   ```
2. Start Python's built-in web server:
   ```bash
   python -m http.server 8000
   ```
3. Open your browser and navigate to: **[http://localhost:8000](http://localhost:8000)**
