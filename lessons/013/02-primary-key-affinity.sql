CREATE TABLE cards(id INT PRIMARY KEY);
INSERT INTO cards(id) VALUES(NULL),(NULL);
SELECT rowid,id FROM cards ORDER BY rowid;
CREATE TABLE labels(code TEXT PRIMARY KEY);
INSERT INTO labels VALUES(NULL),(NULL);
SELECT count(*) FROM labels;
CREATE TABLE shadow(rowid TEXT);
INSERT INTO shadow VALUES('label');
SELECT rowid,_rowid_ FROM shadow;
