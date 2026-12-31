-- Recovery codes for a lost phone, and a count that ends a person's sessions when an
-- admin resets their sign-in.

ALTER TABLE users ADD COLUMN sign_in_resets int NOT NULL DEFAULT 0;

-- Only a hash of each code is kept. A used code is deleted.
CREATE TABLE recovery_codes (
  user_id uuid NOT NULL REFERENCES users,
  company_id uuid NOT NULL REFERENCES companies,
  code_hash text NOT NULL,
  PRIMARY KEY (user_id, code_hash)
);

ALTER TABLE recovery_codes ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON recovery_codes
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

GRANT SELECT, INSERT, DELETE ON recovery_codes TO ${appUser};
