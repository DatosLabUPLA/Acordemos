from Acordemos.settings import *

# Hermetic regression environment. No messages leave the Docker test process.
ALLOWED_HOSTS = ['testserver', 'acordemos.test', 'acordemos.datoslab.cl']
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
PASSWORD_HASHERS = ['django.contrib.auth.hashers.PBKDF2PasswordHasher']
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
