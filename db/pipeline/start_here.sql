/* ============================================================
   START HERE. Eight queries for the job search database
   Dialect: DuckDB. Run one at a time.
   jobs = one row per job ad, companies = one row per company, people = one row per person
   recruiters and people_i_know = the same people, filtered
   ============================================================ */

-- 1. Companies where I have a job to send and I know someone. Grain: one row per company
WITH
warm_companies
AS
(
    -- keep companies with an open job and at least one person
    SELECT c.company,
                       c.sector,
                       c.jobs_to_send,
                       c.people_in_my_list,
                       c.linkedin_people_count,
                       c.my_tier
    FROM companies c
    WHERE 1=1
    AND c.jobs_to_send > 0
    AND (c.people_in_my_list > 0 OR c.linkedin_people_count > 0)
)
-- best first: most open jobs, then most people
SELECT w.*
FROM warm_companies w
ORDER BY 3 DESC, 4 DESC;

-- 2. People at one company. Change the name in the last line. Grain: one row per person
SELECT p.person,
                p.company,
                p.role,
                p.person_type,
                p.last_talk,
                p.next_step,
                p.linkedin_url
FROM people p
WHERE 1=1
AND p.company ILIKE '%company b%';

-- 3. Target companies I never sent a CV to. Grain: one row per company
SELECT c.company,
                c.target_lists,
                c.open_roles_israel,
                c.analyst_roles,
                c.careers_url
FROM companies c
WHERE 1=1
AND c.target_lists IS NOT NULL
AND c.jobs_sent = 0
ORDER BY 4 DESC NULLS LAST, 3 DESC NULLS LAST;

-- 4. Startups I do not have yet, 51 people or more. Grain: one row per company
SELECT d.*
FROM companies_to_discover d
WHERE 1=1
AND d.employees_min >= 51
ORDER BY d.last_round_date DESC NULLS LAST;

-- 5. Type my own notes. A refresh never overwrites them
UPDATE edits.companies
SET my_tier = 'A', my_note = 'why I like them'
WHERE 1=1
AND company = 'Change me';

-- 6. What needs a human eye, from the last refresh. Grain: one row per check
SELECT k.check_name,
                k.bad_rows,
                k.meaning
FROM ops.checks k
WHERE 1=1
AND k.bad_rows > 0;

-- 7. Recruiters with a job I can send at their company. Grain: one row per recruiter
SELECT r.person,
                r.company,
                r.last_talk,
                r.next_step,
                c.jobs_to_send
FROM recruiters r
LEFT JOIN companies c ON c.company_id = r.company_id
WHERE 1=1
AND c.jobs_to_send > 0
ORDER BY 5 DESC, 2;

-- 8. People I know, by company. Grain: one row per person
SELECT k.person,
                k.company,
                k.person_type,
                k.role,
                k.how_i_know_them
FROM people_i_know k
WHERE 1=1
ORDER BY 2 NULLS LAST, 1;
