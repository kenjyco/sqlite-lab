CREATE TABLE tight(n VARCHAR(10)) STRICT;
SELECT count(*) FROM sqlite_schema WHERE name='tight';
