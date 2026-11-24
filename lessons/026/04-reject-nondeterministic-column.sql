CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));
SELECT count(*) FROM sqlite_schema WHERE name='parcel';
