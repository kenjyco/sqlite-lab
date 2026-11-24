BEGIN;
UPDATE stock SET n=5 WHERE id=1;
SAVEPOINT inner_work;
UPDATE stock SET n=6 WHERE id=1;
ROLLBACK TO inner_work;
SELECT n FROM stock WHERE id=1;
RELEASE inner_work;
COMMIT;
SELECT n FROM stock WHERE id=1;
