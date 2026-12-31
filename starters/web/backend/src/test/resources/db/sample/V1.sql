-- Sample rows for UpgradeTest, as the database is after V1. Made-up values only.
INSERT INTO companies (id, name)
VALUES ('00000000-0000-0000-0000-000000000001', 'Sample company');

INSERT INTO users (id, company_id, email, name, role, password_hash)
VALUES ('00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000001',
        'sample.person@example.com', 'Sample person', 'ADMIN', 'not-a-real-hash');

INSERT INTO history (company_id, actor_id, action, subject)
VALUES ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000002',
        'added', 'Sample line');
