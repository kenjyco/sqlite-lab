INSERT INTO tally VALUES('red',1);
INSERT INTO tally VALUES('red',2) ON CONFLICT(k) DO UPDATE SET n=tally.n+excluded.n RETURNING k,n;
SELECT k,n FROM tally ORDER BY k;
