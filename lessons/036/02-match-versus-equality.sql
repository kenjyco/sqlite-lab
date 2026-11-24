INSERT INTO notes(rowid,body) VALUES(1,'green hill'),(2,'blue lake');
SELECT rowid FROM notes WHERE notes MATCH 'blue' ORDER BY rowid;
SELECT rowid FROM notes WHERE body='blue' ORDER BY rowid;
