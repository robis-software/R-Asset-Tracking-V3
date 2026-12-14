from __future__ import absolute_import, unicode_literals
import os
from celery import Celery,app
os.environ.setdefault('DJANGO_SETTINGS_MODULE','AssetTracking.settings')
app = Celery('AssetTracking')
app.config_from_object('django.conf.settings',namespace='CELERY')
app.autodiscover_tasks()

@app.task(bind=True)
def autogenrprt(self):
    print(f'Request:{self.request!r}')