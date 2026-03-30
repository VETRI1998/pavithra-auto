"""
Pavithra Auto Consulting — Flask Backend
=========================================
Runs on Python 3.8+ with Flask.
On Hostinger: uses passenger_wsgi.py as entry point.

API Routes:
  POST   /api/admin/login          — admin login → returns session token
  POST   /api/admin/logout         — logout
  GET    /api/vehicles             — list all vehicles (public)
  POST   /api/vehicles             — add vehicle (admin only)
  PUT    /api/vehicles/<id>        — update vehicle (admin only)
  DELETE /api/vehicles/<id>        — delete vehicle (admin only)
  POST   /api/vehicles/<id>/image  — upload/replace image (admin only)
  DELETE /api/vehicles/<id>/image  — remove image (admin only)
  GET    /uploads/<filename>       — serve uploaded images
  GET    /                         — serve index.html
  GET    /admin                    — serve admin.html
"""

import os
import json
import uuid
import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import render_template

from flask import (
    Flask, request, jsonify, session,
    send_from_directory, send_file, abort
)
from werkzeug.utils import secure_filename

# ── CONFIG ────────────────────────────────────────────────────────────────────

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR  = os.path.join(BASE_DIR, 'static')
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
UPLOAD_DIR  = os.path.join(BASE_DIR, 'uploads')
DATA_FILE   = os.path.join(BASE_DIR, 'vehicles.json')

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'gif'}
MAX_IMAGE_SIZE_MB   = 8

# !! CHANGE THESE BEFORE DEPLOYING !!
ADMIN_PASSWORD  = 'pavithra2026'          # Admin login password
SECRET_KEY      = 'change-this-secret-key-before-deploy-2026'

app = Flask(__name__, static_folder=STATIC_DIR, template_folder=TEMPLATE_DIR)
app.secret_key = SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = MAX_IMAGE_SIZE_MB * 1024 * 1024
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

# ── HELPERS ───────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_vehicles():
    """Load vehicles from JSON file. Returns list."""
    if not os.path.exists(DATA_FILE):
        return _seed_defaults()
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_vehicles(vehicles):
    """Persist vehicles list to JSON file."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, ensure_ascii=False, indent=2)


def next_id(vehicles):
    return max((v['id'] for v in vehicles), default=0) + 1


def get_badge_class(badge):
    mapping = {
        'CAR': 'badge-car',
        'NEW IN': 'badge-new',
        'LOAD AUTO': 'badge-auto',
        'SEATED AUTO': 'badge-auto',
    }
    return mapping.get(badge, 'badge-car')


def require_admin(f):
    """Decorator — blocks route if admin not logged in."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return jsonify({'error': 'Unauthorized. Please log in.'}), 401
        return f(*args, **kwargs)
    return decorated


# ── DEFAULT DATA ──────────────────────────────────────────────────────────────

def _seed_defaults():
    defaults = [
        {'id':1,'type':'car','brand':'Maruti Suzuki','name':'Swift','year':'2003–2026','fuel':'Petrol','body':'Hatchback','mileage':'17–23 kmpl','price':'₹1.8L – ₹7.5L','priceNum':180000,'badge':'CAR','badgeClass':'badge-car','tagline':'Budget-Friendly','desc':'1.2L Petrol, 2003–2026 models available. Excellent city car, smooth engine, great mileage. All variants from LXi to ZXi.','image':''},
        {'id':2,'type':'car','brand':'Maruti Suzuki','name':'WagonR','year':'2000–2026','fuel':'Petrol/CNG','body':'Tall-boy','mileage':'18–34 kmpl','price':'₹1.2L – ₹6.5L','priceNum':120000,'badge':'CAR','badgeClass':'badge-car','tagline':'Best Seller','desc':'Tall-boy hatchback, spacious interior, 2000–2026 models. Best family car for city and highway. CNG & Petrol variants available.','image':''},
        {'id':3,'type':'car','brand':'Mahindra','name':'Bolero','year':'2002–2026','fuel':'Diesel','body':'7-Seater SUV','mileage':'14–16 kmpl','price':'₹2.5L – ₹9L','priceNum':250000,'badge':'CAR','badgeClass':'badge-car','tagline':'Rugged & Reliable','desc':'Rugged SUV built for Indian roads. 2002–2026 models. Power-packed diesel engine, spacious 7–9 seater.','image':''},
        {'id':4,'type':'car','brand':'Mahindra','name':'Scorpio','year':'2003–2026','fuel':'Diesel','body':'7-Seater SUV','mileage':'13–15 kmpl','price':'₹3.5L – ₹12L','priceNum':350000,'badge':'NEW IN','badgeClass':'badge-new','tagline':'Popular Choice','desc':'The iconic Indian SUV. 2003–2026 models. Powerful diesel, bold design, 7+2 seater.','image':''},
        {'id':5,'type':'car','brand':'Hyundai','name':'i20','year':'2008–2026','fuel':'Petrol/Diesel','body':'Hatchback','mileage':'17–24 kmpl','price':'₹2.5L – ₹9.5L','priceNum':250000,'badge':'CAR','badgeClass':'badge-car','tagline':'Premium Hatch','desc':'Premium hatchback with stylish design. 2008–2026 models. Petrol & Diesel, smooth ride, excellent build quality.','image':''},
        {'id':6,'type':'car','brand':'Maruti Suzuki','name':'Alto','year':'2000–2026','fuel':'Petrol/CNG','body':'Entry Hatch','mileage':'22–30 kmpl','price':'₹0.8L – ₹4.5L','priceNum':80000,'badge':'CAR','badgeClass':'badge-car','tagline':'Most Affordable','desc':"India's most affordable and fuel-efficient car. 2000–2026 models. Ideal first car, easy maintenance.","image":''},
        {'id':7,'type':'auto','brand':'Load Auto','name':'Cargo Pickup Auto','year':'2000–2020','fuel':'Diesel','body':'3-Wheeler','mileage':'600–1200kg Load','price':'₹0.6L – ₹2.8L','priceNum':60000,'badge':'LOAD AUTO','badgeClass':'badge-auto','tagline':'Work Ready','desc':'Heavy-duty 3-wheeler cargo auto. 2000–2020 models. Ideal for goods transport, agriculture, and small business.','image':''},
        {'id':8,'type':'auto','brand':'Seated Auto','name':'Passenger Rickshaw','year':'2000–2020','fuel':'CNG/Petrol','body':'3-Wheeler','mileage':'3–4 Seater','price':'₹0.4L – ₹1.8L','priceNum':40000,'badge':'SEATED AUTO','badgeClass':'badge-auto','tagline':'Transport Business','desc':'Classic 3-wheeler passenger auto. 2000–2020 models. Ideal for local transport business.','image':''},
        {'id':9,'type':'auto','brand':'Load Auto','name':'Mini Truck Auto','year':'2002–2020','fuel':'Diesel','body':'Heavy Load','mileage':'1–2 Ton Capacity','price':'₹0.8L – ₹3.2L','priceNum':80000,'badge':'LOAD AUTO','badgeClass':'badge-auto','tagline':'Heavy Duty','desc':'Heavy-load 3-wheel mini truck. 2002–2020 models. Ideal for agriculture, shop deliveries, and construction.','image':''},
    ]
    save_vehicles(defaults)
    return defaults


# ── AUTH ROUTES ───────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json(force=True)
    password = data.get('password', '')
    if password == ADMIN_PASSWORD:
        session.permanent = True
        session['admin_logged_in'] = True
        return jsonify({'success': True, 'message': 'Login successful'})
    return jsonify({'success': False, 'error': 'Incorrect password'}), 401


@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    session.clear()
    return jsonify({'success': True})


@app.route('/api/admin/check', methods=['GET'])
def admin_check():
    return jsonify({'loggedIn': bool(session.get('admin_logged_in'))})


# ── VEHICLE ROUTES ────────────────────────────────────────────────────────────

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Public: return all vehicles. Optionally filter by ?type=car or ?type=auto"""
    vehicles = load_vehicles()
    vtype = request.args.get('type')
    if vtype:
        vehicles = [v for v in vehicles if v.get('type') == vtype]
    return jsonify(vehicles)


@app.route('/api/vehicles', methods=['POST'])
@require_admin
def add_vehicle():
    """Admin: add a new vehicle (JSON body, no image — use /image route for that)."""
    data = request.get_json(force=True)
    vehicles = load_vehicles()

    required = ['brand', 'name', 'price', 'type']
    for field in required:
        if not data.get(field, '').strip():
            return jsonify({'error': f'Missing required field: {field}'}), 400

    vehicle = {
        'id':         next_id(vehicles),
        'type':       data.get('type', 'car'),
        'brand':      data.get('brand', '').strip(),
        'name':       data.get('name', '').strip(),
        'year':       data.get('year', '—').strip(),
        'fuel':       data.get('fuel', '—').strip(),
        'body':       data.get('body', '—').strip(),
        'mileage':    data.get('mileage', '—').strip(),
        'price':      data.get('price', '').strip(),
        'priceNum':   int(data.get('priceNum', 0)),
        'tagline':    data.get('tagline', '').strip(),
        'desc':       data.get('desc', '').strip(),
        'badge':      data.get('badge', 'CAR'),
        'badgeClass': get_badge_class(data.get('badge', 'CAR')),
        'image':      '',
        'createdAt':  datetime.utcnow().isoformat(),
    }
    vehicles.append(vehicle)
    save_vehicles(vehicles)
    return jsonify(vehicle), 201


@app.route('/api/vehicles/<int:vehicle_id>', methods=['PUT'])
@require_admin
def update_vehicle(vehicle_id):
    """Admin: update vehicle details (not image — use /image for that)."""
    vehicles = load_vehicles()
    idx = next((i for i, v in enumerate(vehicles) if v['id'] == vehicle_id), None)
    if idx is None:
        return jsonify({'error': 'Vehicle not found'}), 404

    data = request.get_json(force=True)
    v = vehicles[idx]

    updatable = ['brand','name','year','fuel','body','mileage','price','priceNum','tagline','desc','badge','type']
    for field in updatable:
        if field in data:
            v[field] = data[field]

    if 'badge' in data:
        v['badgeClass'] = get_badge_class(data['badge'])

    v['updatedAt'] = datetime.utcnow().isoformat()
    vehicles[idx] = v
    save_vehicles(vehicles)
    return jsonify(v)


@app.route('/api/vehicles/<int:vehicle_id>', methods=['DELETE'])
@require_admin
def delete_vehicle(vehicle_id):
    """Admin: delete a vehicle and its image file."""
    vehicles = load_vehicles()
    vehicle = next((v for v in vehicles if v['id'] == vehicle_id), None)
    if not vehicle:
        return jsonify({'error': 'Vehicle not found'}), 404

    # Delete image file from disk if it exists
    if vehicle.get('image'):
        img_filename = vehicle['image'].split('/')[-1]
        img_path = os.path.join(UPLOAD_DIR, img_filename)
        if os.path.exists(img_path):
            os.remove(img_path)

    vehicles = [v for v in vehicles if v['id'] != vehicle_id]
    save_vehicles(vehicles)
    return jsonify({'success': True, 'deleted_id': vehicle_id})


# ── IMAGE ROUTES ──────────────────────────────────────────────────────────────

@app.route('/api/vehicles/<int:vehicle_id>/image', methods=['POST'])
@require_admin
def upload_image(vehicle_id):
    """Admin: upload or replace the vehicle's photo."""
    vehicles = load_vehicles()
    idx = next((i for i, v in enumerate(vehicles) if v['id'] == vehicle_id), None)
    if idx is None:
        return jsonify({'error': 'Vehicle not found'}), 404

    if 'image' not in request.files:
        return jsonify({'error': 'No image file in request'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use JPG, PNG, or WEBP.'}), 400

    # Delete old image if any
    old_image = vehicles[idx].get('image', '')
    if old_image:
        old_filename = old_image.split('/')[-1]
        old_path = os.path.join(UPLOAD_DIR, old_filename)
        if os.path.exists(old_path):
            os.remove(old_path)

    # Save new image with unique name
    ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
    unique_name = f"vehicle_{vehicle_id}_{uuid.uuid4().hex[:8]}.{ext}"
    save_path = os.path.join(UPLOAD_DIR, unique_name)
    file.save(save_path)

    image_url = f'/uploads/{unique_name}'
    vehicles[idx]['image'] = image_url
    vehicles[idx]['updatedAt'] = datetime.utcnow().isoformat()
    save_vehicles(vehicles)

    return jsonify({'success': True, 'imageUrl': image_url})


@app.route('/api/vehicles/<int:vehicle_id>/image', methods=['DELETE'])
@require_admin
def delete_image(vehicle_id):
    """Admin: remove a vehicle's photo."""
    vehicles = load_vehicles()
    idx = next((i for i, v in enumerate(vehicles) if v['id'] == vehicle_id), None)
    if idx is None:
        return jsonify({'error': 'Vehicle not found'}), 404

    old_image = vehicles[idx].get('image', '')
    if old_image:
        old_filename = old_image.split('/')[-1]
        old_path = os.path.join(UPLOAD_DIR, old_filename)
        if os.path.exists(old_path):
            os.remove(old_path)

    vehicles[idx]['image'] = ''
    vehicles[idx]['updatedAt'] = datetime.utcnow().isoformat()
    save_vehicles(vehicles)
    return jsonify({'success': True})


# ── STATIC FILE SERVING ───────────────────────────────────────────────────────

@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded vehicle images."""
    return send_from_directory(UPLOAD_DIR, filename)


# @app.route('/')
# def index():
#     return send_file(os.path.join(STATIC_DIR, 'index.html'))


@app.route('/admin')
@app.route('/admin.html')
def admin():
    return render_template('admin.html')


# ── ERROR HANDLERS ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': f'Image too large. Max size is {MAX_IMAGE_SIZE_MB}MB.'}), 413


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Server error. Please try again.'}), 500

@app.route('/keep-alive')
def keep_alive():
    return "Keep Alive", 200


# ── RUN (development only) ────────────────────────────────────────────────────


if __name__ == '__main__':
    print("=" * 55)
    print("  Pavithra Auto Consulting — Flask Backend")
    print("=" * 55)

    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
