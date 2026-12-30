-- A person's own photo, and what they are told inside the app.

-- A new photo gets a new id, so that a browser may keep the old one without showing it.
CREATE TABLE photos (
  id uuid PRIMARY KEY,
  user_id uuid NOT NULL UNIQUE REFERENCES users,
  company_id uuid NOT NULL REFERENCES companies,
  image bytea NOT NULL CHECK (length(image) <= 200000)
);

ALTER TABLE photos ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON photos
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

GRANT SELECT, INSERT, DELETE ON photos TO ${appUser};

CREATE TABLE notifications (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES companies,
  user_id uuid NOT NULL REFERENCES users,
  kind text NOT NULL,
  title text NOT NULL,
  body text NOT NULL DEFAULT '',
  -- An address inside the app, such as /team. Empty when there is nothing to open.
  link text NOT NULL DEFAULT '',
  created_at timestamptz NOT NULL DEFAULT now(),
  seen_at timestamptz
);
CREATE INDEX notifications_user ON notifications (user_id, id DESC);
CREATE INDEX notifications_new ON notifications (user_id, id DESC) WHERE seen_at IS NULL;

ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON notifications
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

GRANT SELECT, INSERT, DELETE ON notifications TO ${appUser};
-- What somebody was told is never rewritten, only marked as seen.
GRANT UPDATE (seen_at) ON notifications TO ${appUser};
