CREATE INDEX impossible ON points(random());
SELECT count(*) FROM sqlite_schema WHERE name='impossible';
