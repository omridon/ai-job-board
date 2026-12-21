/* ============================================================
   Funnel by status - Job Board
   Question: how many roles sit at each stage, and what share of
             the sent roles reached an interview?
   Grain:    one row per status
   Dialect:  DuckDB
   Input:    jobs (built by db/build_duckdb.py)
   Output:   status, roles, share_of_all_pct
   Note:     share = roles in status / all roles (total over total)
   ============================================================ */
WITH
by_status
AS
(
    -- count roles per status
    SELECT status, COUNT(*) AS roles
    FROM jobs
    WHERE 1=1
    GROUP BY 1
)
-- each status with its share of all roles
SELECT status,
                roles,
                ROUND(100.0 * roles / SUM(roles) OVER (), 1) AS share_of_all_pct
FROM by_status
ORDER BY 2 DESC;
