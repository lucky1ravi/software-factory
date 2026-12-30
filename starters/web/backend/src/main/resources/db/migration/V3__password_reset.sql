-- Links for a forgotten password. Only a hash of each link's secret is kept, a link
-- works once and for a short time, and only the newest one works.

CREATE TABLE password_resets (
  token_hash text PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES users,
  company_id uuid NOT NULL REFERENCES companies,
  expires_at timestamptz NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX password_resets_user ON password_resets (user_id);

ALTER TABLE password_resets ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON password_resets
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

GRANT SELECT, INSERT, DELETE ON password_resets TO ${appUser};

-- The person who opens a link isn't signed in, so the company isn't known yet.
CREATE FUNCTION company_of_reset(wanted text) RETURNS uuid
  LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS
$$ SELECT company_id FROM password_resets WHERE token_hash = wanted $$;

REVOKE ALL ON FUNCTION company_of_reset(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION company_of_reset(text) TO ${appUser};
