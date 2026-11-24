CREATE TABLE tight(n INTEGER,a ANY) STRICT;
INSERT INTO tight VALUES('3','003');
SELECT n,typeof(n),a,typeof(a) FROM tight;
INSERT INTO tight VALUES('x','003');
SELECT count(*) FROM tight;
