PRAGMA foreign_keys=OFF;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));
INSERT INTO child VALUES(1,9);
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
PRAGMA integrity_check;
PRAGMA foreign_key_check;
