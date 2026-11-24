CREATE TABLE cards(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'blank');
INSERT INTO cards(id) VALUES(7);
SELECT rowid,id,label FROM cards;
SELECT type,name FROM sqlite_schema WHERE name='cards' ORDER BY name;
