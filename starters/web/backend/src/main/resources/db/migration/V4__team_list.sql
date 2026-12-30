-- For the list of people: when two admins change the same person, the second one is told.
ALTER TABLE users ADD COLUMN version int NOT NULL DEFAULT 0;

-- The list is read page by page, sorted by name unless somebody asks for another order.
CREATE INDEX users_by_name ON users (company_id, lower(name), id);
