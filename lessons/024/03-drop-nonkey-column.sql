CREATE TABLE probe(keep INTEGER, discard TEXT);
ALTER TABLE probe DROP COLUMN discard;
SELECT name FROM pragma_table_info('probe') ORDER BY cid;
