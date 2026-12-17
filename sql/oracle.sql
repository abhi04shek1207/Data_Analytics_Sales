-- Optional Oracle port. Load orders.csv by position, skipping header.
CREATE TABLE retail_orders (
 order_id VARCHAR2(12) PRIMARY KEY, order_date DATE, region VARCHAR2(16),
 category VARCHAR2(20), channel VARCHAR2(20), delay NUMBER(3),
 billed NUMBER(12), reason VARCHAR2(30), refund NUMBER(12),
 handling NUMBER(12), retained NUMBER(12),
 CHECK (retained=billed-refund-handling)
);
CREATE OR REPLACE VIEW category_exposure AS
SELECT category, COUNT(*) n, SUM(refund+handling) exposure,
 DENSE_RANK() OVER (ORDER BY SUM(refund+handling) DESC) exposure_rank
FROM retail_orders GROUP BY category;
WITH monthly AS (
 SELECT TRUNC(order_date,'MM') period, SUM(retained) net
 FROM retail_orders GROUP BY TRUNC(order_date,'MM'))
SELECT period,net,net-LAG(net) OVER(ORDER BY period) change_inr
FROM monthly ORDER BY period;
