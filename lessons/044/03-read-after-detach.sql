ATTACH DATABASE ':memory:' AS aux;
CREATE TABLE aux.items(id INTEGER);
DETACH DATABASE aux;
SELECT id FROM aux.items;
PRAGMA database_list;
