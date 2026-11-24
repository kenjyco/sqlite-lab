CREATE TABLE loose(n INTEGER,a ANY);
INSERT INTO loose VALUES('x','003');
SELECT n,typeof(n),a,typeof(a) FROM loose;
