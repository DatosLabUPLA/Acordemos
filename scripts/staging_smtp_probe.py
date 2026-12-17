"""Send one synthetic message to the private Mailpit service in staging."""
import json
import os
from time import sleep
from urllib.request import urlopen
from uuid import uuid4

import django
from django.conf import settings
from django.core.mail import send_mail


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Acordemos.settings')
    django.setup()
    if (settings.EMAIL_BACKEND, settings.EMAIL_HOST, settings.EMAIL_PORT) != (
        'django.core.mail.backends.smtp.EmailBackend', 'mailpit', 1025,
    ):
        raise RuntimeError('The staging probe requires the private Mailpit transport')

    recipient = 'qa@example.test'
    subject = f'Acordemos staging SMTP {uuid4().hex[:12]}'
    if send_mail(subject, 'Synthetic staging message.', None, [recipient]) != 1:
        raise RuntimeError('Django did not send the staging message')

    for _ in range(10):
        with urlopen('http://mailpit:8025/api/v1/messages', timeout=3) as response:
            messages = json.load(response)['messages']
        if any(message['Subject'] == subject
               and any(address['Address'] == recipient for address in message['To'])
               for message in messages):
            print(f'SMTP STAGING PASS: Mailpit received "{subject}" for {recipient}', flush=True)
            return
        sleep(1)
    raise RuntimeError('Mailpit did not report the staging message')


if __name__ == '__main__':
    main()
