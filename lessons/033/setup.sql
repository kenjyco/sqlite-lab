PRAGMA temp_store=MEMORY;
CREATE TABLE points(id INTEGER PRIMARY KEY,x INTEGER,y INTEGER,active INTEGER);
INSERT INTO points VALUES(1,1,2,1),(2,2,1,0),(3,4,5,1);
CREATE INDEX points_expr ON points(x+y);
CREATE INDEX points_live ON points(x) WHERE active=1;
