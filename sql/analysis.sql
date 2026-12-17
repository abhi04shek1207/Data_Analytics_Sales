CREATE UNIQUE INDEX order_key ON orders(id);
DROP VIEW IF EXISTS monthly;
CREATE VIEW monthly AS
WITH m AS (SELECT substr(date,1,7) AS period, SUM(retained) AS net
 FROM orders GROUP BY substr(date,1,7))
SELECT period,net,net-LAG(net) OVER(ORDER BY period) AS change_inr FROM m;
DROP VIEW IF EXISTS breakdown;
CREATE VIEW breakdown AS
SELECT category,count(*) AS n,sum(refund>0) AS returns,sum(refund) AS refunds,
 sum(handling) AS fees,sum(retained) AS net,
 DENSE_RANK() OVER(ORDER BY SUM(refund+handling) DESC) AS exposure_rank
 FROM orders GROUP BY category ORDER BY exposure_rank;
DROP VIEW IF EXISTS risk;
CREATE VIEW risk AS
SELECT CASE WHEN delay>0 THEN 'Late' ELSE 'On time' END AS service,
 count(*) AS n,sum(refund>0) AS returns,round(100.0*avg(refund>0),2) AS rate_pct
 FROM orders GROUP BY service;
