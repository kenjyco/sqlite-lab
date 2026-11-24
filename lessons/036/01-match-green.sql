INSERT INTO notes(rowid,body) VALUES(1,'green hill'),(2,'blue lake');
SELECT rowid FROM notes WHERE notes MATCH 'green' ORDER BY rowid;
