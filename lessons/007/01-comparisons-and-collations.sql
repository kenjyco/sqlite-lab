CREATE TABLE measures(n INTEGER);
INSERT INTO measures VALUES(3);
SELECT n='3', +n='3', 3='3' FROM measures;
SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;
SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');
SELECT 'a' = 'a' COLLATE absent_collation;
SELECT n='3', +n='3', 3='3' FROM measures;
