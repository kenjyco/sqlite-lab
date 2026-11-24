SELECT length('map'), substr('planet',2,3), lower('ABC');
SELECT date('2020-02-28','+1 day'), typeof(date('2020-02-28'));
SELECT date('2020-02-28','+2 days'), strftime('%Y','2020-02-28');
SELECT date('not-a-date');
SELECT missing_scalar(1);
SELECT date('not-a-date');
