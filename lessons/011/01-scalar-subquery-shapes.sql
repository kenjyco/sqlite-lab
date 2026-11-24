SELECT id,EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) FROM bins ORDER BY id;
SELECT id,(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1) FROM bins ORDER BY id;
SELECT (SELECT value FROM contents ORDER BY value);
SELECT (SELECT bin,value FROM contents);
SELECT (SELECT value FROM contents ORDER BY value);
