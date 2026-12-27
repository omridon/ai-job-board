/* ============================================================
   Step 4. Checks. level stop = the run fails and the old database stays
                   level look = a list for you to clean by hand
   Dialect: DuckDB
   ============================================================ */

-- Two spellings that may be one company: one name starts with the other. For a human to decide
CREATE OR REPLACE VIEW ops.maybe_same_company AS
SELECT a.company AS company_a, b.company AS company_b, a.company_id AS id_a, b.company_id AS id_b, a.sources AS sources_a, b.sources AS sources_b
FROM clean.companies a
JOIN clean.companies b ON a.company_id < b.company_id AND length(a.company_id) >= 4 AND starts_with(b.company_id, a.company_id)
LEFT JOIN edits.companies ea ON ea.company_id = a.company_id
LEFT JOIN edits.companies eb ON eb.company_id = b.company_id
WHERE 1=1
AND coalesce(ea.same_as, '') <> 'checked'
AND coalesce(eb.same_as, '') <> 'checked';

-- One full name at two companies: a person who moved, or two people
CREATE OR REPLACE VIEW ops.maybe_same_person AS
SELECT any_value(p.person) AS person, string_agg(coalesce(p.company, 'no company'), ' | ') AS companies, COUNT(*) AS lines
FROM people p
WHERE 1=1
AND p.has_full_name
GROUP BY person_key(p.person)
HAVING COUNT(*) > 1;

CREATE OR REPLACE TABLE ops.checks AS
SELECT 'jobs_same_count_as_source' AS check_name, 'stop' AS level, abs((SELECT COUNT(*) FROM jobs) - (SELECT COUNT(*) FROM raw.board_jobs)) AS bad_rows, 'every job in the file is in the table, none twice' AS meaning
UNION ALL SELECT 'job_id_unique', 'stop', (SELECT COUNT(*) - COUNT(DISTINCT id) FROM jobs), 'one row per job'
UNION ALL SELECT 'company_id_unique', 'stop', (SELECT COUNT(*) - COUNT(DISTINCT company_id) FROM clean.company_facts), 'one row per company'
UNION ALL SELECT 'person_id_unique', 'stop', (SELECT COUNT(*) - COUNT(DISTINCT person_id) FROM clean.people), 'one row per person'
UNION ALL SELECT 'jobs_without_company', 'stop', (SELECT COUNT(*) FROM jobs WHERE company_id IS NULL OR company IS NULL), 'every job belongs to a company'
UNION ALL SELECT 'unknown_status', 'stop', (SELECT COUNT(*) FROM jobs WHERE status NOT IN ('ready', 'applied', 'interviewing', 'parked', 'closed') OR status IS NULL), 'only the five known statuses'
UNION ALL SELECT 'people_lost', 'stop', (SELECT COUNT(DISTINCT name_key) FROM clean.people_all) - (SELECT COUNT(DISTINCT person_key(person)) FROM clean.people), 'every name from the sources is in the table'
UNION ALL SELECT 'maybe_same_company', 'look', (SELECT COUNT(*) FROM ops.maybe_same_company), 'open ops.maybe_same_company and decide'
UNION ALL SELECT 'maybe_same_person', 'look', (SELECT COUNT(*) FROM ops.maybe_same_person), 'open ops.maybe_same_person and decide'
UNION ALL SELECT 'people_first_name_only', 'look', (SELECT COUNT(*) FROM people WHERE NOT has_full_name), 'add the last name in edits.people.correct_name'
UNION ALL SELECT 'edits_without_a_match', 'look', (SELECT COUNT(*) FROM edits.companies e WHERE (e.my_tier IS NOT NULL OR e.my_status IS NOT NULL OR e.my_note IS NOT NULL) AND e.company_id NOT IN (SELECT company_id FROM clean.companies))
    + (SELECT COUNT(*) FROM edits.people e WHERE (e.my_note IS NOT NULL OR e.next_step IS NOT NULL OR e.last_talk IS NOT NULL) AND e.person_id NOT IN (SELECT person_id FROM clean.people)), 'your note belongs to a line that left the sources'
UNION ALL SELECT 'sent_without_a_date', 'look', (SELECT COUNT(*) FROM jobs WHERE status IN ('applied', 'interviewing') AND applied IS NULL), 'add the sent date on the board';
