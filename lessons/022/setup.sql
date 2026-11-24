CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);
INSERT INTO paint VALUES(1,'ochre');
CREATE VIEW palette AS SELECT id,shade FROM paint;
