# 🌐 Deployment Guide - Sweet Haven Bakery

Complete guide to deploy your bakery website for FREE.

## Option 1: Render.com (Recommended)

### Pros
- Free tier available
- Automatic deployments
- Easy setup
- HTTPS included
- Custom domains supported

### Steps

1. **Prepare Your Project**

Update `requirements.txt`:
```
Django==5.0.1
Pillow==10.2.0
gunicorn==21.2.0
whitenoise==6.6.0
```

2. **Update settings.py**

Add to top:
```python
import os
import dj_database_url
```

Update settings:
```python
# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = ['*']  # Update with your domain in production

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Add whitenoise to middleware (after SecurityMiddleware)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add this
    # ... rest of middleware
]
```

3. **Create Render Account**
- Go to [render.com](https://render.com)
- Sign up with GitHub/GitLab

4. **Deploy from Git**
- Click "New +" → "Web Service"
- Connect your repository
- Configure:
  - **Name**: bakery-site
  - **Environment**: Python 3
  - **Build Command**: 
    ```bash
    pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --no-input
    ```
  - **Start Command**: 
    ```bash
    gunicorn bakery_site.wsgi:application
    ```

5. **Environment Variables**
Add in Render dashboard:
```
SECRET_KEY=your-secret-key-here
DEBUG=False
```

6. **Create Superuser**
After deployment, go to Shell tab and run:
```bash
python manage.py createsuperuser
```

---

## Option 2: PythonAnywhere

### Pros
- Free tier available
- Simple file upload
- Beginner-friendly
- Good documentation

### Steps

1. **Create Account**
- Go to [pythonanywhere.com](https://www.pythonanywhere.com)
- Sign up for free account

2. **Upload Files**
- Go to Files tab
- Upload your project as zip
- Extract in home directory

3. **Create Virtual Environment**
```bash
mkvirtualenv --python=/usr/bin/python3.10 bakery
pip install -r requirements.txt
```

4. **Configure Web App**
- Go to Web tab
- Add new web app
- Choose Manual configuration
- Python 3.10

5. **Configure WSGI**
Edit WSGI file:
```python
import os
import sys

path = '/home/yourusername/bakery_site'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'bakery_site.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

6. **Set Static Files**
In Web tab, add:
- URL: `/static/`
- Directory: `/home/yourusername/bakery_site/staticfiles/`

- URL: `/media/`
- Directory: `/home/yourusername/bakery_site/media/`

7. **Run Migrations**
```bash
cd ~/bakery_site
python manage.py migrate
python manage.py collectstatic
python manage.py createsuperuser
```

8. **Reload Web App**

---

## Option 3: Railway.app

### Pros
- Free tier
- GitHub integration
- Automatic deployments

### Steps

1. **Prepare Requirements**
```
Django==5.0.1
Pillow==10.2.0
gunicorn==21.2.0
```

2. **Create railway.json**
```json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "python manage.py migrate && python manage.py collectstatic --no-input && gunicorn bakery_site.wsgi",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

3. **Deploy**
- Go to [railway.app](https://railway.app)
- New Project → Deploy from GitHub
- Select repository
- Add environment variables

---

## Post-Deployment Checklist

### Security
- [ ] Set DEBUG = False
- [ ] Update SECRET_KEY
- [ ] Configure ALLOWED_HOSTS
- [ ] Enable HTTPS
- [ ] Set secure cookie settings:
```python
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
```

### Database
- [ ] Run migrations
- [ ] Create superuser
- [ ] Create baker user
- [ ] Backup database regularly

### Static Files
- [ ] Run collectstatic
- [ ] Configure static file serving
- [ ] Test image uploads

### Testing
- [ ] Test all user flows
- [ ] Test on mobile devices
- [ ] Test order placement
- [ ] Test baker dashboard
- [ ] Test admin analytics

### Optimization
- [ ] Compress images
- [ ] Enable caching
- [ ] Monitor performance
- [ ] Set up error logging

---

## Environment Variables

For production, set these:

```
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=your-database-url (if using PostgreSQL)
```

---

## Custom Domain Setup

### Render
1. Go to Settings
2. Add custom domain
3. Configure DNS records
4. Wait for SSL certificate

### PythonAnywhere
1. Upgrade to paid plan (required for custom domains)
2. Go to Web tab
3. Configure custom domain
4. Update DNS records

---

## Database Migration (SQLite to PostgreSQL)

If you want to use PostgreSQL in production:

1. **Install psycopg2**
```bash
pip install psycopg2-binary
```

2. **Update settings.py**
```python
DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///db.sqlite3',
        conn_max_age=600
    )
}
```

3. **Export data**
```bash
python manage.py dumpdata > data.json
```

4. **Import to new database**
```bash
python manage.py loaddata data.json
```

---

## Monitoring & Maintenance

### Regular Tasks
- Monitor server logs
- Check error reports
- Backup database weekly
- Update dependencies monthly
- Monitor disk space
- Check SSL certificate expiry

### Performance
- Use CDN for static files
- Enable caching
- Optimize database queries
- Compress images
- Minify CSS/JS

---

## Troubleshooting

### Static files not loading
```python
# settings.py
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'store/static')]

# Run
python manage.py collectstatic --clear
```

### 500 Server Error
- Check DEBUG = False in production
- Check logs for detailed error
- Verify all environment variables
- Ensure migrations are run

### Media files not uploading
- Check directory permissions
- Verify MEDIA_ROOT and MEDIA_URL
- Check file upload size limits
- Configure web server to serve media files

---

## Cost Breakdown

### Free Forever
- **Render Free Tier**: 750 hours/month
- **PythonAnywhere Free**: 1 web app
- **Railway Free**: $5 credit/month

### If You Outgrow Free
- **Render**: $7/month (starter)
- **PythonAnywhere**: $5/month (hacker)
- **Railway**: Pay as you go

---

## Support & Resources

- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [Render Django Guide](https://render.com/docs/deploy-django)
- [PythonAnywhere Django Guide](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/)

---

Good luck with your deployment! 🚀
