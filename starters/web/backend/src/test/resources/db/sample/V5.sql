-- Sample rows for UpgradeTest, as the database is after V5. Made-up values only.
INSERT INTO photos (id, user_id, company_id, image)
VALUES ('00000000-0000-0000-0000-000000000003', '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000001', '\x00');

INSERT INTO notifications (company_id, user_id, kind, title)
VALUES ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000002',
        'team', 'Sample notification');
