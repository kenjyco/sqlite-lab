CREATE INDEX chips_color ON chips(color);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
DROP INDEX chips_color;
CREATE INDEX chips_color_n ON chips(color,n);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
PRAGMA index_xinfo(chips_color_n);
