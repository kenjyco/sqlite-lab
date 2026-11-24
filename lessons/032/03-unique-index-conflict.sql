CREATE UNIQUE INDEX chips_unique ON chips(color,n);
INSERT INTO chips VALUES(4,'red',1);
SELECT id FROM chips ORDER BY id;
