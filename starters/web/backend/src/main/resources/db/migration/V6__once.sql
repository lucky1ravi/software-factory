-- What was already done for a call, so that the same call sent again does nothing twice.
CREATE TABLE done_calls (
  company_id uuid NOT NULL REFERENCES companies,
  user_id uuid NOT NULL REFERENCES users,
  -- Made by the screen, one for each thing that a person does.
  call_key text NOT NULL CHECK (length(call_key) BETWEEN 8 AND 100),
  -- A fingerprint of what was sent. It can't be turned back into it.
  sent text NOT NULL,
  answer text,
  done_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, call_key)
);
CREATE INDEX done_calls_old ON done_calls (company_id, done_at);

ALTER TABLE done_calls ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON done_calls
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

GRANT SELECT, INSERT, DELETE ON done_calls TO ${appUser};
GRANT UPDATE (answer) ON done_calls TO ${appUser};
