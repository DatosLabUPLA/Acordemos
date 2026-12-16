import shutil
import tempfile
from datetime import date

from django.contrib.auth.models import Group, Permission, User
from django.core.exceptions import ValidationError
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import (
    Acuerdo, Acta, Archivo, Asistencia, Comentario, Comision, DocumentoLegal,
    Enlace, Integrante, Invitado, Reunion, Tema, TipoDocumentoLegal, TipoRol,
    TipoUnidad, Unidad, Votacion,
)


class WorkflowTests(TestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media)
        settings = override_settings(MEDIA_ROOT=self.media)
        settings.enable()
        self.addCleanup(settings.disable)
        self.user = User.objects.create_superuser('secretary', 'test@example.org', 'test-password')
        tipo = TipoUnidad.objects.create(nombre='Faculty', descripcion='Test')
        unidad = Unidad.objects.create(nombre='Unit', descripcion='Test', FK_TipoUnidad=tipo)
        documento = DocumentoLegal.objects.create(
            num=1, ano=2026, referencia='Test', enlace='https://example.org',
            FK_TipoDocumentoLegal=TipoDocumentoLegal.objects.create(tipo='Resolution'),
        )
        self.comision = Comision.objects.create(
            nombreComision='Commission', descripcion='Test', numeroIntegrante=1,
            quorum=1, FK_DocumentoLegal=documento, FK_Unidad=unidad,
        )
        self.member = Integrante.objects.create(
            FK_User=self.user, FK_Comision=self.comision,
            FK_TipoRol=TipoRol.objects.create(rol='Secretario'),
            fechaInicio=date(2026, 1, 1), fechaTermino=date(2027, 1, 1),
        )
        self.reunion = Reunion.objects.create(
            FK_Comision=self.comision, fechaReunion=date(2026, 12, 20),
            fechaEnvio=timezone.now(), horaReunion='10:00', lugar='Meeting room',
        )
        self.tema = Tema.objects.create(FK_Reunion=self.reunion, tema='Budget')
        self.acuerdo = Acuerdo.objects.create(FK_Tema=self.tema, acuerdo='Approve budget')
        self.attendance = Asistencia.objects.create(
            FK_Integrante=self.member, FK_Reunion=self.reunion, asiste='Si',
        )
        self.client.force_login(self.user, backend='django.contrib.auth.backends.ModelBackend')

    def post(self, name, data, **kwargs):
        response = self.client.post(reverse(name, kwargs=kwargs), data)
        self.assertEqual(response.status_code, 302)
        return response

    def test_password_login_and_logout(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        response = self.client.post(reverse('login'), {
            'username': 'secretary', 'password': 'test-password', 'next': '/admin/',
        })
        self.assertRedirects(response, '/admin/')
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertRedirects(self.client.post(reverse('logout')), '/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_password_and_external_next_are_rejected(self):
        self.client.logout()
        response = self.client.post(reverse('login'), {
            'username': 'secretary', 'password': 'invalid-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        response = self.client.post(reverse('login'), {
            'username': 'secretary', 'password': 'test-password',
            'next': 'https://outside.example.org/',
        })
        self.assertRedirects(response, '/')

    def test_meeting_default_is_timezone_aware(self):
        reunion = Reunion(FK_Comision=self.comision, fechaReunion=date(2026, 12, 20),
                          horaReunion='12:00', lugar='Test')
        self.assertTrue(timezone.is_aware(reunion.fechaEnvio))

    def test_group_names_allow_150_characters(self):
        group = Group(name='g' * 150)
        group.full_clean()
        group.save()
        group.refresh_from_db()
        self.assertEqual(len(group.name), 150)
        group.name += 'g'
        with self.assertRaises(ValidationError):
            group.full_clean()

    def test_user_first_name_allows_150_characters(self):
        self.user.first_name = 'N' * 150
        self.user.full_clean()
        self.user.save()
        self.user.refresh_from_db()
        self.assertEqual(len(self.user.first_name), 150)
        self.user.first_name += 'N'
        with self.assertRaises(ValidationError):
            self.user.full_clean()

    def test_staff_view_permission_is_read_only_in_admin(self):
        reader = User.objects.create_user('reader', 'reader@example.org', 'test-password', is_staff=True)
        reader.user_permissions.add(Permission.objects.get(
            content_type__app_label='Acordemos', codename='view_reunion',
        ))
        self.client.force_login(reader, backend='django.contrib.auth.backends.ModelBackend')
        url = reverse('admin:Acordemos_reunion_change', args=[self.reunion.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(url, {'lugar': 'Forbidden change'}).status_code, 403)
        self.reunion.refresh_from_db()
        self.assertEqual(self.reunion.lugar, 'Meeting room')

    def test_existing_change_permission_still_allows_admin_access(self):
        editor = User.objects.create_user('editor', 'editor@example.org', 'test-password', is_staff=True)
        editor.user_permissions.add(Permission.objects.get(
            content_type__app_label='Acordemos', codename='change_reunion',
        ))
        self.client.force_login(editor, backend='django.contrib.auth.backends.ModelBackend')
        response = self.client.get(reverse('admin:Acordemos_reunion_change', args=[self.reunion.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['has_change_permission'])

    def test_pages_render_with_related_data(self):
        pages = [('home', {}), ('perfil', {}), ('reunionlista', {}), ('acuerdoLista', {}),
                 ('acordemos', {'reunion_id': self.reunion.pk}),
                 ('resumenAcuerdos', {'reunion_id': self.reunion.pk})]
        for name, kwargs in pages:
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)

    def test_create_and_edit_meeting(self):
        data = {'fechaReunion': '2026-12-21', 'horaReunion': '11:00', 'lugar': 'New room'}
        self.post('registroReunion', data, user_id=self.user.pk)
        created = Reunion.objects.get(lugar='New room')
        self.assertEqual(created.FK_Comision_id, self.comision.pk)
        data['lugar'] = 'Updated room'
        self.post('editarReunion', data, reunion_id=created.pk)
        created.refresh_from_db()
        self.assertEqual(created.lugar, 'Updated room')

    def test_invitation_topic_link_and_attendance(self):
        self.post('registroInvitados', {'nombre': 'Guest', 'apellido': 'Test',
                                      'email': 'guest@example.org'}, reunion_id=self.reunion.pk)
        self.assertEqual(Invitado.objects.get().FK_Reunion_id, self.reunion.pk)
        self.post('newTema', {'tema': 'New topic'}, reunion_id=self.reunion.pk)
        self.assertEqual(Tema.objects.get(tema='New topic').FK_Reunion_id, self.reunion.pk)
        self.post('crearEnlace', {'url': 'https://example.org', 'descripcion': 'Reference'},
                  tema_id=self.tema.pk)
        self.assertEqual(Enlace.objects.get().FK_Tema_id, self.tema.pk)
        self.post('pasarAsistencia', {'asiste': 'No', 'justificacion': 'Unavailable',
                                    'observacion': 'Test'},
                  integrante_id=self.member.pk, reunion_id=self.reunion.pk)
        self.assertTrue(Asistencia.objects.filter(FK_Reunion=self.reunion, asiste='No').exists())

    def test_agreement_vote_comment_and_status(self):
        self.post('crearacuerdo', {'acuerdo': 'New agreement'},
                  tema_id=self.tema.pk, reunion_id=self.reunion.pk)
        created = Acuerdo.objects.get(acuerdo='New agreement')
        args = {'acuerdo_id': created.pk, 'asistencia_id': self.attendance.pk,
                'reunion_id': self.reunion.pk}
        self.post('votacionAcuerdo', {'voto': 1}, **args)
        self.assertEqual(Votacion.objects.get().FK_Asistencia_id, self.attendance.pk)
        self.post('comentariosAcuerdos', {'comentario': 'Approved'}, **args)
        self.assertEqual(Comentario.objects.get().FK_Acuerdo_id, created.pk)
        self.post('editarAcuerdo', {'estado': 'Aceptado'},
                  acuerdo_id=created.pk, reunion_id=self.reunion.pk)
        created.refresh_from_db()
        self.assertEqual(created.estado, 'Aceptado')

    def test_uploads_are_stored_and_readable(self):
        self.post('crearArchivo', {'media': SimpleUploadedFile('reference.txt', b'reference'),
                                  'descripcion': 'Reference'}, tema_id=self.tema.pk)
        self.post('subirActa', {'media': SimpleUploadedFile('minutes.txt', b'minutes')},
                  acuerdo_id=self.acuerdo.pk)
        for record, expected in [(Archivo.objects.get(), b'reference'), (Acta.objects.get(), b'minutes')]:
            record.media.open('rb')
            try:
                self.assertEqual(record.media.read(), expected)
            finally:
                record.media.close()

    def test_pdf_is_generated(self):
        response = self.client.get(reverse('generarPDF', kwargs={'reunion_id': self.reunion.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF-'))

    def test_email_reaches_test_outbox(self):
        Invitado.objects.create(FK_Reunion=self.reunion, nombre='Guest', apellido='Test',
                                email='guest@example.org')
        self.post('enviarCorreo', {}, reunion_id=self.reunion.pk)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual({message.to[0] for message in mail.outbox},
                         {'guest@example.org', self.user.email})
