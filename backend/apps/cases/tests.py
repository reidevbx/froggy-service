from unittest.mock import patch

from django.test import TestCase, tag, override_settings
from django.utils import timezone
from django.core.management import call_command
from django.core.exceptions import ValidationError

from django_fsm import TransitionNotAllowed

from apps.cases.models import Case, CaseHistory, State
from apps.arranges.models import Arrange


class CaseModelTestCase(TestCase):
    def setUp(self):
        """Load fixtures"""
        call_command('loaddata', 'region', verbosity=0)
        call_command('loaddata', 'type', verbosity=0)
        call_command('loaddata', 'case.test.yaml', verbosity=0)
        call_command('loaddata', 'sendgrid-template.yaml', verbosity=0)

        self.case = Case.objects.first()
        self.case_history = CaseHistory.objects.first()

    def test_manager_update(self):
        Case.objects.create(**self.case.to_dict())
        Case.objects.create(**self.case.to_dict())

        self.assertEqual(Case.objects.count(), 3)
        new_title = '\u53F0\u5317\u5E02\u677E\u5C71\u5340\u5FA9\u8208\u5317\u8DEF'
        new_username = 'John Doe'
        Case.objects.all().update(title=new_title, username=new_username)

        self.assertEqual(Case.objects.filter(title=new_title).count(), 3)
        self.assertEqual(Case.objects.filter(username=new_username).count(), 3)


class CaseCrudTestCase(TestCase):
    def setUp(self):
        """Load fixtures"""
        call_command('loaddata', 'region', verbosity=0)
        call_command('loaddata', 'type', verbosity=0)
        call_command('loaddata', 'case.test.yaml', verbosity=0)
        call_command('loaddata', 'sendgrid-template.yaml', verbosity=0)

        self.case = Case.objects.filter(state='draft').first()
        self.case_history = CaseHistory.objects.first()

    def test_set_up(self):
        self.assertTrue(Case.objects.count() > 0)
        self.assertTrue(CaseHistory.objects.count() > 0)

    def test_transition(self):
        qs = CaseHistory.objects.filter(case=self.case)

        self.case.save()
        self.assertEqual(qs.count(), 1)

        with self.assertRaises(TransitionNotAllowed):
            self.case.arrange()

        self.case.username = 'John Doe'
        self.case.save()
        self.assertEqual(qs.count(), 2)
        self.case.arrange()
        self.case.save()
        self.assertIsNotNone(self.case.open_time)
        self.assertEqual(qs.count(), 3)

        with self.assertRaises(TransitionNotAllowed):
            self.case.close()

        arrange = Arrange.objects.create(case=self.case, title='1', content='1', order=1)

        with self.assertRaises(TransitionNotAllowed):
            self.case.close()

        with self.assertRaises(TransitionNotAllowed):
            arrange.publish()

        arrange.arrange_time = timezone.now()
        arrange.publish()
        arrange.save()

        self.case.close()
        self.case.save()
        self.assertIsNotNone(self.case.close_time)
        self.assertEqual(qs.count(), 4)
        self.case.save()
        self.assertEqual(qs.count(), 4)

    def test_case_update(self):
        # Update via instance
        title = self.case.title
        self.case.title = 'new title'
        self.case.save()
        qs = CaseHistory.objects.filter(case=self.case)
        self.assertEqual(qs.count(), 2)

        # Update via Queryset
        Case.objects.filter(id=self.case.id).update(title='new title 2')
        qs = CaseHistory.objects.filter(case=self.case)
        self.assertEqual(qs.count(), 3)

        self.assertEqual(self.case.first_history.title, title)

    def test_case_delete(self):
        self.case.delete()
        qs = CaseHistory.objects.filter(case=self.case)
        self.assertEqual(qs.count(), 0)


@tag('state-machine')
@override_settings(SENDGRID_API_KEY='test-key', USE_SENDGRID=True)
@patch('apps.mails.models.SendGridMail.send_template')
class CaseStateMachineTestCase(TestCase):
    """涵蓋 Case django-fsm 狀態機所有 transition 與條件守衛。

    所有 transition 內部都會建立 SendGridMail（對外呼叫），
    故以 class-level patch 將 send_template 隔離，測試只驗證狀態流轉邏輯。
    """

    def setUp(self):
        call_command('loaddata', 'region', verbosity=0)
        call_command('loaddata', 'type', verbosity=0)
        call_command('loaddata', 'case.test.yaml', verbosity=0)
        call_command('loaddata', 'sendgrid-template.yaml', verbosity=0)
        self.case = Case.objects.filter(state=State.DRAFT).first()

    def _make_arrangeable(self):
        """編輯一次以滿足 can_arrange（歷史 > 1 筆）。"""
        self.case.username = 'John Doe'
        self.case.save()

    # --- can_arrange 守衛 ---
    def test_arrange_blocked_without_edit(self, _mock):
        """未編輯過的草稿無法成案（can_arrange 失敗）。"""
        with self.assertRaises(TransitionNotAllowed):
            self.case.arrange()

    def test_arrange_success(self, _mock):
        """編輯過後可成案，open_time 被設定，狀態轉為 arranged。"""
        self._make_arrangeable()
        self.case.arrange()
        self.case.save()
        self.assertEqual(self.case.state, State.ARRANGED)
        self.assertIsNotNone(self.case.open_time)

    # --- disapprove 路徑（現有測試完全沒覆蓋）---
    def test_disapprove_blocked_without_info(self, _mock):
        """未填不受理資訊時無法設為不受理（can_disapprove 失敗）。"""
        with self.assertRaises(TransitionNotAllowed):
            self.case.disapprove()

    def test_disapprove_success(self, _mock):
        """填寫不受理資訊後可設為不受理，狀態轉為 disapproved 並設 close_time。"""
        self.case.disapprove_info = '不符受理範圍'
        self.case.save()
        self.case.disapprove()
        self.case.save()
        self.assertEqual(self.case.state, State.DISAPPROVED)
        self.assertIsNotNone(self.case.close_time)

    # --- can_close 守衛 ---
    def test_close_blocked_until_arranges_published(self, _mock):
        """處理中案件須所有處理進度發布後才能結案。"""
        self._make_arrangeable()
        self.case.arrange()
        self.case.save()

        # 尚無 arrange，無法結案
        with self.assertRaises(TransitionNotAllowed):
            self.case.close()

        arrange = Arrange.objects.create(case=self.case, title='1', content='1', order=1)

        # 有未發布的 arrange，仍無法結案
        with self.assertRaises(TransitionNotAllowed):
            self.case.close()

        arrange.arrange_time = timezone.now()
        arrange.publish()
        arrange.save()

        self.case.close()
        self.case.save()
        self.assertEqual(self.case.state, State.CLOSED)
        self.assertIsNotNone(self.case.close_time)

    # --- rearrange 路徑：從 disapproved/closed 設回處理中（現有測試沒覆蓋）---
    def test_rearrange_from_disapproved(self, _mock):
        """不受理的案件可重新設回處理中，並在 disapprove_info 附註。"""
        self.case.disapprove_info = '不符受理範圍'
        self.case.save()
        self.case.disapprove()
        self.case.save()
        self.assertEqual(self.case.state, State.DISAPPROVED)

        self.case.rearrange()
        self.case.save()
        self.assertEqual(self.case.state, State.ARRANGED)
        self.assertIn('設回處理中', self.case.disapprove_info)

    def test_rearrange_from_closed(self, _mock):
        """已結案的案件可重新設回處理中。"""
        self._make_arrangeable()
        self.case.arrange()
        self.case.save()
        arrange = Arrange.objects.create(case=self.case, title='1', content='1', order=1)
        arrange.arrange_time = timezone.now()
        arrange.publish()
        arrange.save()
        self.case.close()
        self.case.save()
        self.assertEqual(self.case.state, State.CLOSED)

        self.case.rearrange()
        self.case.save()
        self.assertEqual(self.case.state, State.ARRANGED)
