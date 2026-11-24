SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;
SELECT count(*),sum(x) FROM readings WHERE 0;
SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;
SELECT x FROM readings WHERE sum(x)>0;
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
