"""Host Python 3.9+; Docker required. Uses disposable resources and no live env file."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import uuid

from database_fingerprint import compare_fingerprints

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', type=Path, help='Consistent private SQLite backup (read-only source)')
    parser.add_argument('--media', type=Path, help='Private media directory; defaults to backup sibling media/')
    parser.add_argument('--from-image', help='Previous-stage WSGI image used to create a legacy synthetic database')
    args = parser.parse_args()
    if args.database and args.from_image:
        parser.error('Choose either --database or --from-image')
    project = 'acordemos-check-' + uuid.uuid4().hex[:12]
    environment = dict(os.environ, DJANGO_SECRET_KEY=secrets.token_urlsafe(48),
                       DJANGO_ALLOWED_HOSTS='acordemos.test', COMPOSE_PROJECT_NAME=project,
                       GOOGLE_OAUTH2_KEY='test-client', GOOGLE_OAUTH2_SECRET='test-secret',
                       DJANGO_EMAIL_BACKEND='django.core.mail.backends.dummy.EmailBackend',
                       EMAIL_HOST='localhost', EMAIL_PORT='587', EMAIL_HOST_USER='',
                       EMAIL_HOST_PASSWORD='', DEFAULT_FROM_EMAIL='test@example.org')
    compose = ['docker', 'compose', '--env-file', '.env.example', '-p', project, '-f', 'compose.yaml']
    evidence = ROOT / '.migration-results' / project
    evidence.mkdir(parents=True)
    sequence = 0

    def run(command, input_text=None, expected=0):
        nonlocal sequence
        sequence += 1
        result = subprocess.run(command, cwd=ROOT, env=environment, input=input_text,
                                text=True, encoding='utf-8', errors='replace', capture_output=True)
        (evidence / ('{:02d}.log'.format(sequence))).write_text(
            result.stdout + result.stderr, encoding='utf-8')
        if result.returncode != expected:
            raise RuntimeError('Check failed. Inspect {} ({})'.format(evidence, command[:4]))
        return result.stdout

    def execute(service, *command, input_text=None):
        return run(compose + ['exec', '-T', service] + list(command), input_text)

    def snapshot():
        return json.loads(execute('django', 'python', 'scripts/database_fingerprint.py',
                                  '/data/GestorAcuerdos.sqlite3'))

    def media_snapshot():
        code = ("import hashlib,json,os; result={};\n"
                "for root, dirs, files in os.walk('/data/media'):\n"
                " for name in files:\n"
                "  path=os.path.join(root,name)\n"
                "  with open(path,'rb') as source: result[os.path.relpath(path,'/data/media')]=hashlib.sha256(source.read()).hexdigest()\n"
                "print(json.dumps(result,sort_keys=True))")
        return json.loads(execute('django', 'python', '-c', code))

    def http(path, expected):
        code = ("import urllib.request,urllib.error; "
                "r=urllib.request.Request('http://web:8000" + path + "', "
                "headers={'Host':'acordemos.test','X-Forwarded-Proto':'https'});\n"
                "try:\n response=urllib.request.urlopen(r); status=response.status\n"
                "except urllib.error.HTTPError as error:\n status=error.code\n"
                "assert status==" + str(expected) + ", status\n")
        execute('django', 'python', '-c', code)

    original_digest = None
    if args.database:
        args.database = args.database.resolve(strict=True)
        original_digest = hashlib.sha256(args.database.read_bytes()).hexdigest()
        if args.media is None and (args.database.parent / 'media').is_dir():
            args.media = args.database.parent / 'media'
    if args.media:
        args.media = args.media.resolve(strict=True)
    try:
        run([sys.executable, '-m', 'unittest', 'discover', '-s', 'scripts', '-p', 'test_*.py'])
        print('Building isolated production images', flush=True)
        run(compose + ['build'])
        execute_command = ['python', '-Wd', 'manage.py']
        for command in [['check'], ['makemigrations', '--check', '--dry-run'],
                        ['test', 'Apps.Acordemos', '--verbosity', '1']]:
            run(compose + ['run', '--rm', '--no-deps', '-e',
                           'DJANGO_SETTINGS_MODULE=migration.test_settings', 'django']
                + execute_command + command)
        print('Functional tests and schema checks passed', flush=True)
        run(compose + ['up', '-d', '--wait', '--wait-timeout', '60'])
        execute('django', 'python', '-m', 'pip', 'check')
        http('/', 503)
        container = run(compose + ['ps', '-q', 'django']).strip()
        if args.database:
            with tempfile.TemporaryDirectory(prefix=project) as directory:
                target = Path(directory) / 'GestorAcuerdos.sqlite3'
                source = sqlite3.connect(args.database.as_uri() + '?mode=ro', uri=True)
                destination = sqlite3.connect(str(target))
                try:
                    source.backup(destination)
                finally:
                    destination.close()
                    source.close()
                run(['docker', 'cp', str(target), container + ':/data/import/GestorAcuerdos.sqlite3'])
        else:
            seed = ("from django.contrib.auth.models import User,Group,Permission; "
                    "from social_django.models import UserSocialAuth; "
                    "u=User.objects.create_user('fixture','fixture@example.org','fixture-only-password',"
                    "last_name='Legacy surname',is_staff=True); "
                    "g=Group.objects.create(name='legacy-group'); "
                    "g.permissions.add(Permission.objects.get(content_type__app_label='Acordemos',"
                    "codename='change_reunion')); u.groups.add(g); "
                    "u.user_permissions.add(Permission.objects.get(content_type__app_label='auth',"
                    "codename='change_user')); "
                    "UserSocialAuth.objects.create(user=u,provider='google-oauth2',uid=u.email,"
                    "extra_data={'access_token':'fixture-token','nested':{'roles':['reader','writer']}})")
            if args.from_image:
                mounts = json.loads(run(['docker', 'inspect', container]))[0]['Mounts']
                volume = next(m['Name'] for m in mounts if m['Destination'] == '/data')
                if not volume.startswith(project + '_'):
                    raise RuntimeError('Legacy fixture volume does not belong to test project')
                previous = ['docker', 'run', '--rm', '-e', 'DJANGO_SECRET_KEY',
                            '-e', 'ACORDEMOS_DATA_DIR=/data/import', '-v', volume + ':/data',
                            '--entrypoint', 'python', args.from_image, 'manage.py']
                run(previous + ['migrate', '--noinput'])
                run(previous + ['shell', '-c', seed])
            else:
                execute('django', 'env', 'ACORDEMOS_DATA_DIR=/data/import',
                        'python', 'manage.py', 'migrate', '--noinput')
                execute('django', 'env', 'ACORDEMOS_DATA_DIR=/data/import',
                        'python', 'manage.py', 'shell', '-c', seed)
        expected_data = json.loads(execute('django', 'python', 'scripts/database_fingerprint.py',
                                           '/data/import/GestorAcuerdos.sqlite3'))
        execute('django', 'python', '-c', "open('/data/media/check.txt','wb').write(b'attachment')")
        if args.media:
            run(['docker', 'cp', str(args.media) + '/.', container + ':/data/media'])
        expected_media = media_snapshot()
        run(compose + ['up', '-d', '--force-recreate', '--wait', '--wait-timeout', '60'])
        view_models = json.loads(execute('django', 'python', 'manage.py', 'shell', '--verbosity', '0', '-c',
            "import json; from django.apps import apps; "
            "print(json.dumps(sorted(m._meta.label_lower.lower() for m in apps.get_models() "
            "if 'view' in m._meta.default_permissions)))"))
        execute('django', 'setpriv', '--reuid=10001', '--regid=10001', '--clear-groups',
                'python', 'manage.py', 'migrate', '--noinput')
        migrated_data = snapshot()
        compare_fingerprints(expected_data, migrated_data, view_models)
        if not set(view_models).issubset(set(migrated_data['auth_permission']['view_models'].values())):
            raise RuntimeError('Expected model view permissions are missing')
        if not args.database:
            execute('django', 'python', 'manage.py', 'shell', '-c',
                "from django.contrib.auth.models import User; "
                "from django.contrib.auth.hashers import check_password; "
                "u=User.objects.get(username='fixture'); "
                "assert check_password('fixture-only-password',u.password); "
                "assert u.has_perm('auth.change_user'); "
                "assert u.has_perm('Acordemos.change_reunion'); "
                "assert not u.has_perm('Acordemos.view_reunion')")
        if media_snapshot() != expected_media:
            raise RuntimeError('Media changed after import')
        for path in ['/', '/admin/login/', '/static/css/landing-page.css', '/static/media/check.txt']:
            http(path, 200)
        http('/static/GestorAcuerdos.sqlite3', 404)
        # Destroy containers, retain this test project's volume, then recreate.
        run(compose + ['down'])
        run(compose + ['up', '-d', '--wait', '--wait-timeout', '60'])
        if snapshot() != migrated_data:
            raise RuntimeError('Data changed across container recreation')
        if media_snapshot() != expected_media:
            raise RuntimeError('Media changed across container recreation')
        http('/static/media/check.txt', 200)
        if args.database and hashlib.sha256(args.database.read_bytes()).hexdigest() != original_digest:
            raise RuntimeError('Source backup changed')
        version = execute('django', 'python', '-c',
                          'import django,sys; print(django.get_version()); print(sys.version.split()[0])').splitlines()
        report = {'passed': True, 'django': version[0], 'python': version[1],
                  'source': 'private-backup' if args.database else 'synthetic',
                  'from_image': args.from_image,
                  'tables': expected_data, 'source_unchanged': True,
                  'new_view_permissions': migrated_data.get('auth_permission', {}).get('count', 0)
                                          - expected_data.get('auth_permission', {}).get('count', 0),
                  'container_recreation': True, 'media_files': len(expected_media)}
        (evidence / 'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        print('PASS Django {} / Python {}; import, data and persistence verified. {}'.format(
            version[0], version[1], evidence), flush=True)
    finally:
        # Project identity is random and task-owned; never target a user's volume.
        run(compose + ['down', '--volumes', '--remove-orphans'])


if __name__ == '__main__':
    main()
