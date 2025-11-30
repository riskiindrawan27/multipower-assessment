-- Part A analytical queries for Multi Power Aditama assessment

-- 1. Top Movers: top 10 fastest-moving parts across all branches
SELECT
    part_number,
    SUM(qty) AS total_qty_sold
FROM sales
GROUP BY part_number
ORDER BY total_qty_sold DESC
LIMIT 10;


-- 2. Restocking Needs: stock_on_hand strictly less than min_stock
SELECT
    branch,
    part_number,
    part_name,
    category,
    stock_on_hand,
    min_stock,
    (min_stock - stock_on_hand) AS replenishment_qty
FROM inventory
WHERE stock_on_hand < min_stock
ORDER BY branch, part_number;


-- 3. Lost Sales Analysis:
WITH alt_inventory AS (
    SELECT
        i.part_number       AS primary_part,
        i.alt_part_number   AS alt_part,
        inv.branch,
        inv.stock_on_hand   AS alt_stock_on_hand
    FROM interchange i
    JOIN inventory inv
      ON i.alt_part_number = inv.part_number
),
alt_sales AS (
    SELECT DISTINCT branch, part_number
    FROM sales
),
oos_primary AS (
    SELECT inv.branch, inv.part_number
    FROM inventory inv
    WHERE inv.stock_on_hand = 0
)
SELECT DISTINCT
    s.sale_id,
    s.branch,
    s.customer,
    s.part_number          AS requested_part,
    s.qty,
    ai.alt_part            AS available_alternate,
    ai.alt_stock_on_hand
FROM sales s
JOIN oos_primary op
  ON s.branch = op.branch
 AND s.part_number = op.part_number
JOIN alt_inventory ai
  ON s.branch = ai.branch
 AND s.part_number = ai.primary_part
LEFT JOIN alt_sales a_s
  ON a_s.branch = s.branch
 AND a_s.part_number = ai.alt_part
WHERE ai.alt_stock_on_hand > 0
  AND a_s.part_number IS NULL
ORDER BY s.branch, s.sale_id;


-- 4. Supply Chain Optimization:
WITH part_demand AS (
    SELECT
        part_number,
        SUM(qty) AS total_qty_sold,
        RANK() OVER (ORDER BY SUM(qty) DESC) AS rnk
    FROM sales
    GROUP BY part_number
),
top_part AS (
    SELECT part_number
    FROM part_demand
    WHERE rnk = 1
),
excess_stock AS (
    SELECT
        inv.branch,
        inv.part_number,
        inv.stock_on_hand,
        inv.min_stock,
        (inv.stock_on_hand - inv.min_stock) AS excess_qty
    FROM inventory inv
    JOIN top_part tp
      ON inv.part_number = tp.part_number
    WHERE inv.stock_on_hand > inv.min_stock
)
SELECT *
FROM excess_stock
ORDER BY excess_qty DESC
LIMIT 1;
