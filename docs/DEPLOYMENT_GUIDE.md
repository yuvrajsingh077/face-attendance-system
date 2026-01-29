# Deployment Guide - Face Authentication Attendance System

## Table of Contents
1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Local Deployment](#local-deployment)
3. [Cloud Deployment Options](#cloud-deployment-options)
4. [Security Hardening](#security-hardening)
5. [Performance Optimization](#performance-optimization)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)
7. [Backup and Recovery](#backup-and-recovery)

---

## Pre-Deployment Checklist

### Legal and Compliance
- [ ] Legal review completed
- [ ] Privacy policy created
- [ ] User consent forms prepared
- [ ] GDPR/CCPA compliance verified
- [ ] Data retention policy defined
- [ ] Biometric data handling procedures documented

### Technical Requirements
- [ ] All tests passed (see TESTING_GUIDE.md)
- [ ] Security audit completed
- [ ] Performance benchmarks met
- [ ] Backup strategy defined
- [ ] Monitoring tools configured
- [ ] Error logging implemented

### Documentation
- [ ] API documentation complete
- [ ] User manual created
- [ ] Admin guide prepared
- [ ] Troubleshooting guide ready
- [ ] Runbook for operations team

---

## Local Deployment

### For Small Organizations (<50 users)

#### Hardware Requirements
```
Server/Computer:
- CPU: 4+ cores (Intel i5/i7 or AMD equivalent)
- RAM: 8GB minimum, 16GB recommended
- Storage: 50GB SSD minimum
- Camera: 720p or better

Network:
- Stable internet connection
- Local network (LAN) for faster access
- Router with port forwarding capability (if external access needed)
```

#### Installation Steps

1. **Prepare the server:**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3 python3-pip cmake git

# Install system libraries
sudo apt install -y build-essential libopenblas-dev liblapack-dev
sudo apt install -y libx11-dev libgtk-3-dev
```

2. **Clone and setup:**
```bash
# Clone repository
git clone <repository-url>
cd face_attendance_system

# Run setup
chmod +x setup.sh
./setup.sh
```

3. **Configure for production:**
```bash
# Edit configuration
nano backend/config.py
```

```python
# config.py
DEBUG = False
HOST = '0.0.0.0'  # Listen on all interfaces
PORT = 5001
SECRET_KEY = 'your-secret-key-here'  # Generate strong key
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload

# Database
DATABASE_PATH = '/var/lib/face_attendance/data'

# Security
REQUIRE_AUTH = True
SESSION_TIMEOUT = 3600  # 1 hour
RATE_LIMIT = "100/hour"
```

4. **Run as service (systemd):**
```bash
# Create service file
sudo nano /etc/systemd/system/face-attendance.service
```

```ini
[Unit]
Description=Face Authentication Attendance System
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/face_attendance_system/backend
Environment="PATH=/usr/bin"
ExecStart=/usr/bin/python3 /opt/face_attendance_system/backend/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable face-attendance
sudo systemctl start face-attendance
sudo systemctl status face-attendance
```

5. **Setup Nginx reverse proxy:**
```bash
sudo apt install -y nginx

sudo nano /etc/nginx/sites-available/face-attendance
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 20M;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/face-attendance /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

6. **Setup SSL with Let's Encrypt:**
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
sudo certbot renew --dry-run  # Test auto-renewal
```

---

## Cloud Deployment Options

### Option 1: AWS Deployment

#### Architecture
```
Internet
    ↓
Elastic Load Balancer (HTTPS)
    ↓
EC2 Instance(s)
    ├── Flask Application
    ├── Face Recognition Engine
    └── Local Storage
    ↓
S3 (Face Images Backup)
RDS (Optional: Database)
CloudWatch (Monitoring)
```

#### Steps

1. **Launch EC2 Instance:**
```bash
Instance Type: t3.medium or better
OS: Ubuntu 22.04 LTS
Storage: 50GB GP3 SSD
Security Group: Allow ports 22, 80, 443
```

2. **Install application:**
```bash
# SSH into instance
ssh -i key.pem ubuntu@<instance-ip>

# Follow local deployment steps
```

3. **Configure S3 for image backup:**
```python
# Add to config.py
import boto3

S3_BUCKET = 'face-attendance-images'
S3_REGION = 'us-east-1'

def backup_to_s3(local_path, s3_key):
    s3 = boto3.client('s3')
    s3.upload_file(local_path, S3_BUCKET, s3_key)
```

4. **Setup Auto Scaling (optional):**
```bash
# Create AMI from configured instance
# Create Launch Template
# Create Auto Scaling Group
# Configure Load Balancer
```

**Estimated Costs:**
- t3.medium: ~$30/month
- Storage: ~$5/month
- Data transfer: ~$10/month
- **Total: ~$45-50/month**

### Option 2: Google Cloud Platform

#### Steps

1. **Create Compute Engine instance:**
```bash
Machine type: e2-standard-2
Boot disk: Ubuntu 22.04, 50GB
Region: Choose closest to users
```

2. **Setup Cloud Storage:**
```python
from google.cloud import storage

def upload_to_gcs(local_path, blob_name):
    client = storage.Client()
    bucket = client.bucket('face-attendance-bucket')
    blob = bucket.blob(blob_name)
    blob.upload_from_filename(local_path)
```

3. **Configure Load Balancer and CDN**

**Estimated Costs:** Similar to AWS (~$40-50/month)

### Option 3: Docker Deployment

#### Dockerfile

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    cmake \
    build-essential \
    libopenblas-dev \
    liblapack-dev \
    libx11-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# Create data directories
RUN mkdir -p backend/data/faces backend/data/attendance backend/models

# Expose port
EXPOSE 5000

# Run application
CMD ["python", "backend/app.py"]
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./data:/app/backend/data
      - ./models:/app/backend/models
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web
    restart: always
```

#### Deploy with Docker

```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 4: Heroku (Simple Deployment)

```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create face-attendance-app

# Add buildpacks
heroku buildpacks:add --index 1 heroku/python
heroku buildpacks:add --index 2 https://github.com/heroku/heroku-buildpack-apt

# Create Aptfile
echo "cmake" > Aptfile
echo "libopenblas-dev" >> Aptfile

# Create Procfile
echo "web: gunicorn backend.app:app" > Procfile

# Deploy
git push heroku main

# Scale up
heroku ps:scale web=1
```

**Note:** Heroku may not be ideal for face recognition due to:
- Limited CPU/memory on free tier
- Dyno restart issues
- File system not persistent

---

## Security Hardening

### 1. Network Security

```bash
# Configure firewall
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# Limit SSH access
sudo nano /etc/ssh/sshd_config
```

```
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

### 2. Application Security

#### Add authentication

```python
# backend/auth.py
from functools import wraps
from flask import request, jsonify
import jwt

SECRET_KEY = 'your-secret-key'

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token required'}), 401
        
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user = data['user_id']
        except:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# Protect routes
@app.route('/api/register', methods=['POST'])
@token_required
def register_user(current_user):
    # ... existing code
```

#### Add rate limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/register', methods=['POST'])
@limiter.limit("10 per hour")
def register_user():
    # ... existing code
```

#### Input validation

```python
from marshmallow import Schema, fields, ValidationError

class RegisterSchema(Schema):
    name = fields.Str(required=True, validate=lambda x: len(x) <= 100)
    employee_id = fields.Str(required=True, validate=lambda x: len(x) <= 50)
    image = fields.Str(required=True)

@app.route('/api/register', methods=['POST'])
def register_user():
    try:
        schema = RegisterSchema()
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    # ... continue processing
```

### 3. Data Encryption

```python
# Encrypt face encodings at rest
from cryptography.fernet import Fernet

# Generate key (store securely!)
key = Fernet.generate_key()
cipher = Fernet(key)

# Encrypt before saving
encrypted_data = cipher.encrypt(pickle.dumps(face_encodings))

# Decrypt when loading
face_encodings = pickle.loads(cipher.decrypt(encrypted_data))
```

### 4. Database Security

```python
# Use proper database instead of JSON files
from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    employee_id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    face_encoding = Column(String, nullable=False)  # Encrypted
    registered_at = Column(DateTime, nullable=False)

# Create database connection
engine = create_engine('postgresql://user:password@localhost/attendance')
Base.metadata.create_all(engine)
```

---

## Performance Optimization

### 1. Code Optimization

```python
# Use multiprocessing for concurrent requests
from concurrent.futures import ProcessPoolExecutor

executor = ProcessPoolExecutor(max_workers=4)

def process_face_async(image_data):
    future = executor.submit(recognize_face, image_data)
    return future.result()
```

### 2. Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/users')
@cache.cached(timeout=300)  # Cache for 5 minutes
def get_users():
    # ... existing code
```

### 3. Database Indexing

```python
# Add index for faster lookups
class User(Base):
    __tablename__ = 'users'
    
    employee_id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), index=True)
```

### 4. Image Optimization

```python
def optimize_image(image):
    """Resize image to optimal size for processing"""
    height, width = image.shape[:2]
    
    # Resize if too large
    if width > 1280:
        scale = 1280 / width
        image = cv2.resize(image, None, fx=scale, fy=scale)
    
    return image
```

### 5. Use GPU Acceleration (if available)

```python
# Use CNN model with CUDA
face_locations = face_recognition.face_locations(
    image, 
    model="cnn",  # More accurate but requires GPU
    number_of_times_to_upsample=1
)
```

---

## Monitoring and Maintenance

### 1. Application Monitoring

```python
# Add logging
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/app.log',
    maxBytes=10000000,
    backupCount=5
)
handler.setLevel(logging.INFO)

app.logger.addHandler(handler)

@app.route('/api/authenticate', methods=['POST'])
def authenticate_user():
    app.logger.info(f'Authentication attempt from {request.remote_addr}')
    # ... existing code
```

### 2. Health Check Endpoint

```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'registered_users': len(known_face_names),
        'disk_space': get_disk_usage(),
        'memory': get_memory_usage()
    })
```

### 3. Prometheus Metrics

```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)

# Custom metrics
registration_counter = metrics.counter(
    'registrations_total',
    'Total registrations'
)

authentication_histogram = metrics.histogram(
    'authentication_duration_seconds',
    'Authentication duration'
)
```

### 4. Error Tracking

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()]
)
```

### 5. Automated Alerts

```python
def send_alert(message):
    """Send alert via email or Slack"""
    # Email
    import smtplib
    # ... send email
    
    # Slack
    import requests
    webhook_url = 'your-slack-webhook'
    requests.post(webhook_url, json={'text': message})

# Monitor disk space
def check_disk_space():
    usage = psutil.disk_usage('/')
    if usage.percent > 90:
        send_alert(f'Disk space critical: {usage.percent}%')
```

---

## Backup and Recovery

### 1. Automated Backups

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/face_attendance"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup data
tar -czf $BACKUP_DIR/data_$DATE.tar.gz \
    /opt/face_attendance_system/backend/data

# Backup database (if using PostgreSQL)
pg_dump attendance > $BACKUP_DIR/db_$DATE.sql

# Backup to S3
aws s3 sync $BACKUP_DIR s3://your-backup-bucket/

# Keep only last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete

echo "Backup completed: $DATE"
```

```bash
# Schedule with cron
crontab -e

# Run daily at 2 AM
0 2 * * * /opt/face_attendance_system/backup.sh
```

### 2. Disaster Recovery Plan

**Recovery Time Objective (RTO):** 4 hours
**Recovery Point Objective (RPO):** 24 hours

#### Recovery Steps:

1. **Restore from backup:**
```bash
# Extract backup
tar -xzf data_YYYYMMDD_HHMMSS.tar.gz

# Restore to application directory
cp -r data/* /opt/face_attendance_system/backend/data/
```

2. **Verify data integrity:**
```python
# Check encodings
python3 -c "
import pickle
with open('models/face_encodings.pkl', 'rb') as f:
    data = pickle.load(f)
    print(f'Users: {len(data[\"names\"])}')
"
```

3. **Test system:**
```bash
# Start application
sudo systemctl start face-attendance

# Test authentication
curl -X POST http://localhost:5000/api/authenticate \
    -H "Content-Type: application/json" \
    -d '{"image": "...", "action": "punch-in"}'
```

---

## Scaling Considerations

### Horizontal Scaling

```
Load Balancer
    ├── App Server 1
    ├── App Server 2
    └── App Server 3
         ↓
    Shared Storage (NFS/S3)
    Central Database
```

### Vertical Scaling

| Users | Recommended Specs |
|-------|------------------|
| < 50 | 2 CPU, 4GB RAM |
| 50-200 | 4 CPU, 8GB RAM |
| 200-500 | 8 CPU, 16GB RAM |
| 500+ | Multiple servers + load balancer |

---

## Maintenance Schedule

### Daily
- [ ] Check error logs
- [ ] Monitor disk space
- [ ] Review authentication attempts
- [ ] Check system health

### Weekly
- [ ] Review performance metrics
- [ ] Check backup status
- [ ] Update documentation
- [ ] Test disaster recovery

### Monthly
- [ ] Security audit
- [ ] Performance optimization
- [ ] User feedback review
- [ ] Update dependencies

### Quarterly
- [ ] Full system audit
- [ ] Capacity planning
- [ ] Feature updates
- [ ] Legal compliance review

---

**Version:** 1.0  
**Last Updated:** January 2026
