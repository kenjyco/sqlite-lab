SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;
