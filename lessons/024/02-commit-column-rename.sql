BEGIN;
ALTER TABLE labels RENAME COLUMN name TO title;
COMMIT;
SELECT id,title FROM labels ORDER BY id;
