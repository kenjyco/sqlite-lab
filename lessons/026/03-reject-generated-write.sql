CREATE TABLE parcel(n INTEGER,doubled INTEGER AS(n*2));
INSERT INTO parcel(n,doubled) VALUES(3,6);
SELECT count(*) FROM parcel;
