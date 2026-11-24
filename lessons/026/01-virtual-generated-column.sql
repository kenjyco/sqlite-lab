CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) VIRTUAL);
INSERT INTO parcel(n) VALUES(3);
SELECT n,doubled FROM parcel;
UPDATE parcel SET n=4;
SELECT n,doubled FROM parcel;
