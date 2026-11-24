BEGIN;
INSERT INTO stamps VALUES(2,'b');
INSERT OR ROLLBACK INTO stamps VALUES(3,'c'),(4,'a');
SELECT id,code FROM stamps ORDER BY id;
