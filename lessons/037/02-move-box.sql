INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);
UPDATE boxes SET minx=3,maxx=4,miny=3,maxy=4 WHERE id=1;
SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;
