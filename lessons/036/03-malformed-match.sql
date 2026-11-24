INSERT INTO notes VALUES('green hill');
SELECT rowid FROM notes WHERE notes MATCH '"';
SELECT rowid FROM notes WHERE notes MATCH 'green' ORDER BY rowid;
