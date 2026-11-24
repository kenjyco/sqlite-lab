UPDATE gauge SET n=-1 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT count(*) FROM changes;
