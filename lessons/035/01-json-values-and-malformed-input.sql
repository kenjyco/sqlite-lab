SELECT json_valid('{"n":1}');
SELECT json_extract('{"n":1}','$.n'),typeof(json_extract('{"n":1}','$.n'));
SELECT '{"n":2}' -> '$.n', typeof('{"n":2}' -> '$.n'), '{"n":2}' ->> '$.n', typeof('{"n":2}' ->> '$.n');
SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);
SELECT json_extract('{"n":null}','$.n'),json_extract('{}','$.n'),json_valid('bad');
SELECT json_extract('bad','$.n');
SELECT json_valid('bad');
