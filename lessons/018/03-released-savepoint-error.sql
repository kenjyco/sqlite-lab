BEGIN;
SAVEPOINT inner_work;
RELEASE inner_work;
ROLLBACK TO inner_work;
ROLLBACK;
SELECT n FROM stock WHERE id=1;
