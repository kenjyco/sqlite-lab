SELECT n,typeof(n),t,typeof(t),hex(b),typeof(b) FROM jars ORDER BY id;
INSERT INTO jars VALUES(2,'x','x','x');
SELECT n,typeof(n),typeof(b) FROM jars WHERE id=2;
