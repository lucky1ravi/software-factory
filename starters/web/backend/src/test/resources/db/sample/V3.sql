INSERT INTO password_resets (token_hash, user_id, company_id, expires_at)
VALUES ('not-a-real-hash', '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000001', now() + interval '1 hour');
