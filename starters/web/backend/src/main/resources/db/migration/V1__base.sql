-- Companies are kept apart by the database itself (row level security): a query that
-- forgets to filter still sees only the rows of the company that it runs for.

-- The app's login. AppLogin.java gives it its password, which never stands in a file.
DO $do$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '${appUser}') THEN
    CREATE ROLE ${appUser} NOLOGIN;
  END IF;
END
$do$;

CREATE FUNCTION current_company() RETURNS uuid LANGUAGE sql STABLE AS
$$ SELECT NULLIF(current_setting('app.company_id', true), '')::uuid $$;

CREATE TABLE companies (
  id uuid PRIMARY KEY,
  name text NOT NULL CHECK (length(name) BETWEEN 1 AND 200)
);

CREATE TABLE users (
  id uuid PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES companies,
  email text NOT NULL UNIQUE CHECK (email = lower(email)),
  name text NOT NULL CHECK (length(name) BETWEEN 1 AND 200),
  role text NOT NULL CHECK (role IN ('ADMIN', 'MEMBER')),
  password_hash text NOT NULL,
  must_change_password boolean NOT NULL DEFAULT true,
  second_factor_secret text,
  second_factor_confirmed boolean NOT NULL DEFAULT false,
  second_factor_last_step bigint NOT NULL DEFAULT 0,
  failed_sign_ins int NOT NULL DEFAULT 0,
  locked_until timestamptz,
  active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX users_company ON users (company_id);

CREATE TABLE history (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  company_id uuid NOT NULL REFERENCES companies,
  actor_id uuid NOT NULL REFERENCES users,
  action text NOT NULL,
  subject text NOT NULL,
  happened_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX history_company ON history (company_id, id DESC);

CREATE FUNCTION refuse_change() RETURNS trigger LANGUAGE plpgsql AS
$$ BEGIN RAISE EXCEPTION 'History can''t be changed'; END $$;

CREATE TRIGGER history_is_final BEFORE UPDATE OR DELETE ON history
  FOR EACH ROW EXECUTE FUNCTION refuse_change();

ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE history ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_company ON companies
  USING (id = current_company()) WITH CHECK (id = current_company());
CREATE POLICY own_company ON users
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());
CREATE POLICY own_company ON history
  USING (company_id = current_company()) WITH CHECK (company_id = current_company());

-- Before signing in, the company isn't known yet. These two answer only that much.
CREATE FUNCTION company_of_email(wanted text) RETURNS uuid
  LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS
$$ SELECT company_id FROM users WHERE email = wanted $$;

CREATE FUNCTION has_any_company() RETURNS boolean
  LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS
$$ SELECT EXISTS (SELECT 1 FROM companies) $$;

REVOKE ALL ON FUNCTION company_of_email(text), has_any_company() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION company_of_email(text), has_any_company() TO ${appUser};
GRANT SELECT, INSERT ON companies TO ${appUser};
GRANT SELECT, INSERT, UPDATE ON users TO ${appUser};
GRANT SELECT, INSERT ON history TO ${appUser};
