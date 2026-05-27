from unittest.mock import patch, MagicMock

from python_http_client.exceptions import HTTPError
from django.test import TestCase, tag, override_settings
from django.core.management import call_command
from apps.mails.models import SendGridMail, SendGridMailTemplate
from apps.cases.models import Case


@tag('mail')
@override_settings(SENDGRID_API_KEY='test-key', USE_SENDGRID=True)
class SendGridTestCase(TestCase):
    """SendGrid 相關測試。

    所有對外的 SendGrid API 呼叫皆以 mock 隔離，測試只驗證本系統的邏輯，
    不依賴外部服務或 SENDGRID_API_KEY。
    """

    def setUp(self):
        """Load fixtures"""
        call_command('loaddata', 'region', verbosity=0)
        call_command('loaddata', 'type', verbosity=0)
        call_command('loaddata', 'case.test.yaml', verbosity=0)
        call_command('loaddata', 'sendgrid-template.yaml', verbosity=0)

        self.case = Case.objects.first()

    @patch('apps.mails.models.sendgrid.SendGridAPIClient')
    def test_template_save_invalid_raises(self, mock_client):
        """建立樣板時會驗證樣板是否存在，無效 id 應拋出 HTTPError。"""
        # 模擬 retrieve_template() 取得樣板時 SendGrid 回傳 HTTPError
        mock_client.return_value.client.templates._.return_value.get.side_effect = \
            HTTPError(404, 'not found', 'wrong-id', {})
        with self.assertRaises(HTTPError):
            SendGridMailTemplate.objects.create(tid='wrong-id', name='Test Template')

    @patch('apps.mails.models.sendgrid.SendGridAPIClient')
    def test_template_retrieve(self, mock_client):
        """retrieve_template() 應回傳 SendGrid 的回應物件。"""
        mock_response = MagicMock(status_code=200)
        mock_client.return_value.client.templates._.return_value.get.return_value = mock_response
        for template in SendGridMailTemplate.objects.all():
            response = template.retrieve_template()
            self.assertEqual(response.status_code, 200)

    @patch('apps.mails.models.SendGridMail.send_template')
    def test_send(self, mock_send_template):
        """寄信成功（API 回 202）時，紀錄的 success 應為 True。"""
        mock_send_template.return_value = MagicMock(status_code=202)

        instance = self.case
        data = {
            'number': instance.number,
            'username': instance.username,
            'title': instance.title,
            'datetime': instance.create_time,
            'content': instance.content,
            'location': instance.location,
        }
        template = SendGridMailTemplate.objects.filter(name='收件通知').first()

        self.assertIsNotNone(template)

        mail = SendGridMail(case=instance, template=template, to_email='travishen.tw@gmail.com', data=data)
        mail.save()
        self.assertTrue(mail.success)

        mail2 = SendGridMail.objects.create(case=instance, template=template,
                                            to_email='travishen.tw@gmail.com', data=data)
        self.assertTrue(mail2.success)

    @patch('apps.mails.models.SendGridMail.send_template')
    def test_send_failure(self, mock_send_template):
        """寄信失敗（API 非 202）時，紀錄的 success 應為 False。"""
        mock_send_template.return_value = MagicMock(status_code=400)

        template = SendGridMailTemplate.objects.filter(name='收件通知').first()
        mail = SendGridMail.objects.create(case=self.case, template=template,
                                           to_email='travishen.tw@gmail.com', data={})
        self.assertFalse(mail.success)
