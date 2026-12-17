import re
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.test import Client, TestCase, override_settings
from django.contrib.auth.models import User
from django.urls import reverse
from social_core.exceptions import AuthResponseError
from social_django.models import UserSocialAuth

from Acordemos.auth_backends import GoogleOAuth2Callback


@override_settings(
    ALLOWED_HOSTS=['acordemos.datoslab.cl'],
    SESSION_ENGINE='django.contrib.sessions.backends.signed_cookies',
    SOCIAL_AUTH_GOOGLE_OAUTH2_KEY='test-client',
    SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET='test-secret',
)
class AuthenticationTests(TestCase):
    def test_admin_login_loads(self):
        response = self.client.get(
            '/admin/login/', {'next': '/admin/'},
            HTTP_HOST='acordemos.datoslab.cl', secure=True,
        )
        self.assertEqual(response.status_code, 200)

    @override_settings(SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'))
    def test_admin_login_accepts_legacy_masked_csrf_cookie_over_https_proxy(self):
        user = User.objects.create_user('staff', password='fixture-password', is_staff=True)
        client = Client(enforce_csrf_checks=True)
        host = 'acordemos.datoslab.cl'
        proxy_headers = {'HTTP_HOST': host, 'HTTP_X_FORWARDED_PROTO': 'https'}
        form = client.get('/admin/login/', **proxy_headers)
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"',
                          form.content.decode()).group(1)
        # A masked form token represents the same secret as pre-4.1 cookies.
        client.cookies['csrftoken'] = token
        response = client.post('/admin/login/', {
            'username': user.username, 'password': 'fixture-password',
            'csrfmiddlewaretoken': token, 'next': '/admin/',
        }, HTTP_ORIGIN='https://' + host, **proxy_headers)
        self.assertRedirects(response, '/admin/', fetch_redirect_response=False)
        self.assertEqual(client.session['_auth_user_id'], str(user.pk))

    def test_google_login_uses_custom_callback(self):
        host = 'acordemos.datoslab.cl'
        client = Client(enforce_csrf_checks=True, HTTP_HOST=host, secure=True)
        url = reverse('social:begin', args=['google-oauth2'])
        self.assertContains(client.get('/', secure=True), f'<form method="post" action="{url}">')
        self.assertEqual(client.get(url, secure=True).status_code, 405)
        self.assertEqual(client.post(url, secure=True).status_code, 403)
        response = client.post(
            url, {'csrfmiddlewaretoken': client.cookies['csrftoken'].value},
            secure=True, HTTP_ORIGIN='https://' + host,
        )
        self.assertEqual(response.status_code, 302)
        params = parse_qs(urlsplit(response['Location']).query)
        self.assertEqual(
            params['redirect_uri'],
            ['https://acordemos.datoslab.cl/auth/google/callback'],
        )

    def test_logout_menu_and_routes_require_csrf_protected_post(self):
        user = User.objects.create_user('member')
        for route in ('salir', 'logout'):
            with self.subTest(route=route):
                client = Client(enforce_csrf_checks=True, HTTP_HOST='acordemos.datoslab.cl')
                client.force_login(user, backend='django.contrib.auth.backends.ModelBackend')
                home = client.get('/')
                self.assertContains(home, '<form method="post" action="/salir/">')
                self.assertContains(home, 'name="csrfmiddlewaretoken"')

                url = reverse(route)
                self.assertEqual(client.get(url).status_code, 405)
                self.assertEqual(client.post(url).status_code, 403)
                self.assertEqual(client.session['_auth_user_id'], str(user.pk))

                response = client.post(url, {'csrfmiddlewaretoken': client.cookies['csrftoken'].value})
                self.assertRedirects(response, '/')
                self.assertNotIn('_auth_user_id', client.session)

    def test_google_callback_exchanges_code_and_starts_session(self):
        host = 'acordemos.datoslab.cl'
        start = self.client.post('/auth/login/google-oauth2/', HTTP_HOST=host, secure=True)
        state = parse_qs(urlsplit(start['Location']).query)['state'][0]
        profile = {'sub': 'test-subject', 'email': 'test@example.org', 'email_verified': True}

        with patch.object(GoogleOAuth2Callback, 'request_access_token',
                          return_value={'access_token': 'test-token'}) as exchange:
            with patch.object(GoogleOAuth2Callback, 'get_json',
                              return_value=profile) as userinfo:
                response = self.client.get(
                    '/auth/google/callback', {'code': 'test-code', 'state': state},
                    HTTP_HOST=host, secure=True,
                )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(exchange.call_args[0][0], 'https://oauth2.googleapis.com/token')
        self.assertEqual(
            exchange.call_args[1]['data']['redirect_uri'],
            'https://acordemos.datoslab.cl/auth/google/callback',
        )
        userinfo.assert_called_once_with(
            'https://www.googleapis.com/oauth2/v3/userinfo',
            headers={'Authorization': 'Bearer test-token'},
        )
        association = UserSocialAuth.objects.get(provider='google-oauth2', uid=profile['email'])
        self.assertEqual(association.id_key, 'email')
        self.assertEqual(self.client.session['_auth_user_id'], str(association.user_id))

    def test_google_rejects_unverified_email(self):
        with patch.object(GoogleOAuth2Callback, 'get_json', return_value={
            'sub': 'test-subject', 'email': 'test@example.org', 'email_verified': False,
        }):
            with self.assertRaises(AuthResponseError):
                GoogleOAuth2Callback().user_data('test-token')

    def test_existing_google_association_keeps_original_user(self):
        user = User.objects.create_user('existing', 'existing@example.org', 'existing-password')
        association = UserSocialAuth.objects.create(
            user=user, provider='google-oauth2', uid=user.email, id_key='email',
        )
        host = 'acordemos.datoslab.cl'
        start = self.client.post('/auth/login/google-oauth2/', HTTP_HOST=host, secure=True)
        state = parse_qs(urlsplit(start['Location']).query)['state'][0]
        with patch.object(GoogleOAuth2Callback, 'request_access_token',
                          return_value={'access_token': 'test-token'}):
            with patch.object(GoogleOAuth2Callback, 'get_json', return_value={
                'sub': 'existing-google-id', 'email': user.email, 'email_verified': True,
            }):
                response = self.client.get(
                    '/auth/google/callback', {'code': 'test-code', 'state': state},
                    HTTP_HOST=host, secure=True,
                )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(UserSocialAuth.objects.count(), 1)
        association.refresh_from_db()
        self.assertEqual(association.uid, user.email)
        self.assertEqual(association.id_key, 'email')
        self.assertEqual(self.client.session['_auth_user_id'], str(user.pk))
