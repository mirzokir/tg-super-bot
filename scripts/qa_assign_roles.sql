-- Assign QA roles after each test user has sent /start once (row exists in users).
-- Replace placeholders with real Telegram IDs.

-- UPDATE users SET role = 'viewer'   WHERE id = <VIEWER_ID>;
-- UPDATE users SET role = 'operator' WHERE id = <OPERATOR_ID>;
-- UPDATE users SET role = 'finance'  WHERE id = <FINANCE_ID>;
-- UPDATE users SET role = 'admin'    WHERE id = <ADMIN_ID>;
-- Super admin: add ID to SUPER_ADMIN_IDS in .env and/or:
-- UPDATE users SET role = 'super_admin' WHERE id = <SUPER_ADMIN_ID>;

-- Reset applicant for re-registration tests:
-- UPDATE users SET role = 'applicant', is_blocked = false WHERE id = <APPLICANT_ID>;
