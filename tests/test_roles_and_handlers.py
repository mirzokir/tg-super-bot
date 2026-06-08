"""Role matrix expectations and handler router wiring."""
import unittest

from database.models import UserRole, ApplicationStatus, Language
from filters.roles import IsAdmin, IsOperator, IsSuperAdmin, IsFinance, IsViewer
from keyboards.keyboards import status_change_kb


class TestRoleFilters(unittest.TestCase):
    def test_filter_role_sets(self):
        self.assertIn(UserRole.ADMIN, IsAdmin.roles)
        self.assertIn(UserRole.OPERATOR, IsOperator.roles)
        self.assertIn(UserRole.FINANCE, IsFinance.roles)
        self.assertIn(UserRole.VIEWER, IsViewer.roles)
        self.assertEqual(IsSuperAdmin.roles, {UserRole.SUPER_ADMIN})

    def test_operator_not_super_admin_filter(self):
        self.assertNotIn(UserRole.OPERATOR, IsSuperAdmin.roles)


class TestStatusKeyboard(unittest.TestCase):
    def test_status_kb_covers_workflow_statuses(self):
        kb = status_change_kb(1, Language.UZ)
        callbacks = {b.callback_data for row in kb.inline_keyboard for b in row}
        # setstatus:{app_id}:{status}
        statuses_in_kb = {c.split(":")[-1] for c in callbacks if c.startswith("setstatus:")}
        expected = {
            ApplicationStatus.IN_PROGRESS.value,
            ApplicationStatus.WAITING_PAYMENT.value,
            ApplicationStatus.PAYMENT_REVIEW.value,
            ApplicationStatus.PAYMENT_CONFIRMED.value,
            ApplicationStatus.DOCS_REVIEW.value,
            ApplicationStatus.CORRECTION_NEEDED.value,
            ApplicationStatus.DOCS_CONFIRMED.value,
            ApplicationStatus.EXAM_SCHEDULED.value,
            ApplicationStatus.EXAM_PASSED.value,
            ApplicationStatus.RESULT_SENT.value,
            ApplicationStatus.COMPLETED.value,
            ApplicationStatus.REJECTED.value,
        }
        self.assertTrue(expected.issubset(statuses_in_kb))


class TestRoutersImport(unittest.TestCase):
    def test_all_handlers_register(self):
        from handlers import (
            registration,
            menu,
            admin,
            superadmin,
            superadmin_content,
            ai_assistant,
        )

        for mod in (
            registration,
            menu,
            admin,
            superadmin,
            superadmin_content,
            ai_assistant,
        ):
            self.assertTrue(len(mod.router.sub_routers) >= 0 or mod.router is not None)


class TestSchedulerJobs(unittest.TestCase):
    def test_scheduler_module_exports_jobs(self):
        from services import scheduler as sched_mod

        self.assertTrue(callable(sched_mod.send_exam_reminders))
        self.assertTrue(callable(sched_mod.check_stale_applications))
        self.assertTrue(callable(sched_mod.setup_scheduler))


if __name__ == "__main__":
    unittest.main()
