UPDATE stock SET n=NULL WHERE id=1;
SELECT id,n FROM stock ORDER BY id;
UPDATE stock SET n=9 WHERE id=99;
SELECT id,n FROM stock ORDER BY id;
