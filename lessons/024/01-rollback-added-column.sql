BEGIN;
ALTER TABLE labels ADD COLUMN rank INTEGER NOT NULL DEFAULT 0;
SELECT id,name,rank FROM labels ORDER BY id;
ROLLBACK;
SELECT name FROM pragma_table_info('labels') ORDER BY cid;
