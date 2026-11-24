UPDATE gauge SET n=3 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT id,old_n,new_n FROM changes ORDER BY id;
