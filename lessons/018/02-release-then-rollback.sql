BEGIN;
SAVEPOINT inner_work;
UPDATE stock SET n=6 WHERE id=1;
RELEASE inner_work;
ROLLBACK;
SELECT n FROM stock WHERE id=1;
