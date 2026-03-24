import os
import sys
from django.core.wsgi import get_wsgi_application

sys.path.append('/var/www/html/BYOH')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sample_django_app.settings')

application = get_wsgi_application()
