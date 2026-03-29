# Pavithra Auto Consulting — Backend Setup Guide

## Project Structure

```
pavithra_auto/
├── app.py                  ← Flask backend (all API routes)
├── passenger_wsgi.py       ← Hostinger entry point
├── requirements.txt        ← Python dependencies
├── vehicles.json           ← Auto-created on first run (vehicle data)
├── uploads/                ← Auto-created (uploaded vehicle photos)
└── static/
    ├── index.html          ← Public website
    └── admin.html          ← Admin panel
```

---

## Step 1 — Change the Admin Password

Open `app.py` and find this line near the top:

```python
ADMIN_PASSWORD  = 'pavithra2026'
SECRET_KEY      = 'change-this-secret-key-before-deploy-2026'
```

Change both to something secure before uploading.

---

## Step 2 — Local Testing (on your PC)

Install Python 3.8+ then run:

```bash
pip install flask werkzeug
python app.py
```

Open: http://localhost:5000
Admin: http://localhost:5000/admin

---

## Step 3 — Deploy on Hostinger

### A) Upload Files
1. Log in to Hostinger hPanel
2. Go to **Files → File Manager**
3. Navigate to your domain's folder (usually `public_html` or a subfolder)
4. Upload the entire `pavithra_auto/` folder contents

### B) Set Up Python App
1. In hPanel → go to **Advanced → Python**
   (Some plans call it "Setup Python App")
2. Click **Create Application**
3. Set:
   - **Python version**: 3.8 or higher
   - **Application root**: `/home/YOUR_USERNAME/pavithra_auto`
   - **Application URL**: your domain (or subdomain)
   - **Application startup file**: `passenger_wsgi.py`
   - **Application Entry point**: `application`
4. Click **Create**

### C) Install Dependencies
1. In hPanel → go to **Terminal** (or SSH in)
2. Run:
```bash
cd ~/pavithra_auto
pip install -r requirements.txt
```

### D) Restart & Test
1. Back in hPanel → Python → click **Restart** on your app
2. Visit your domain — the website should load
3. Visit your-domain.com/admin to access the admin panel

---

## API Reference

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| POST | /api/admin/login | No | Login with password |
| POST | /api/admin/logout | No | Logout |
| GET | /api/admin/check | No | Check if logged in |
| GET | /api/vehicles | No | Get all vehicles (public) |
| POST | /api/vehicles | Admin | Add new vehicle |
| PUT | /api/vehicles/:id | Admin | Update vehicle details |
| DELETE | /api/vehicles/:id | Admin | Delete vehicle |
| POST | /api/vehicles/:id/image | Admin | Upload/replace photo |
| DELETE | /api/vehicles/:id/image | Admin | Remove photo |

---

## Admin Panel Usage

1. Go to `your-domain.com/admin`
2. Enter your password
3. **+ Add Car** or **+ Add Auto** — fill in details and save
4. Click **📷 Photo** button on any vehicle to upload its photo
5. Click **✏ Edit** to change any vehicle's details
6. Click **🗑** to delete a vehicle

The public website at `your-domain.com` shows all vehicles with their photos automatically.

---

## Notes

- **Vehicle data** is stored in `vehicles.json` — back this up regularly
- **Photos** are stored in the `uploads/` folder — back this up too
- The admin session lasts 8 hours then requires re-login
- Images are served directly from `/uploads/filename`
- Max image size: 8MB per photo (JPG, PNG, WEBP supported)
