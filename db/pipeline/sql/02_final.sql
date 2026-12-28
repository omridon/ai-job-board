/* ============================================================
   Step 3. The curated tables you work with
   jobs       one row per job ad
   companies  one row per company (your notes from edits.companies are inside)
   people     one row per person  (your notes from edits.people are inside)
   They stand alone. company_id is there only if you want to join them.
   Dialect: DuckDB
   ============================================================ */

-- One row per job ad
CREATE OR REPLACE TABLE jobs AS
SELECT j.id, j.company, j.title, j.status, j.fit_score, j.fit_label, j.cv_match, j.cv_ceiling, j.history_tag, j.source,
       j.applied, j.closed, j.closed_reason, j.updated, j.link, j.posted, j.live_checked, j.route, j.one_pager, j.next_step,
       j.company_as_posted, j.company_id
FROM clean.jobs j;

-- One row per top need of a job (only jobs whose ad was read)
CREATE OR REPLACE TABLE job_requirements AS
SELECT j.id AS job_id,
       json_extract_string(t.value, '$.req') AS requirement,
       json_extract_string(t.value, '$.top') = 'true' AS in_top_lines,
       json_extract_string(t.value, '$.exact') = 'true' AS exact_words,
       try_cast(json_extract_string(t.value, '$.num') AS BOOLEAN) AS has_number
FROM clean.jobs j, json_each(j.body, '$.align.top5') t;

-- One row per step of a process, in the order it happened
CREATE OR REPLACE TABLE job_steps AS
SELECT j.id AS job_id, j.company,
       t.key::INTEGER + 1 AS step_no,
       json_extract_string(t.value, '$.k') AS kind,
       json_extract_string(t.value, '$.t') AS step,
       try_cast(json_extract_string(t.value, '$.d') AS DATE) AS step_date,
       json_extract_string(t.value, '$.r') AS result
FROM clean.jobs j, json_each(j.body, '$.steps') t;

-- History: add a line only when a job is new or its status changed
INSERT INTO job_status_history
WITH
last_seen
AS
(
    SELECT h.job_id, arg_max(h.status, h.seen_from) AS status
    FROM job_status_history h
    GROUP BY 1
)
SELECT j.id, j.status, getvariable('loaded_at'), getvariable('load_id')
FROM jobs j
LEFT JOIN last_seen l ON l.job_id = j.id
WHERE 1=1
AND l.status IS DISTINCT FROM j.status;

-- Facts from the startup directory, for companies with the same name
CREATE OR REPLACE TABLE clean.directory AS
SELECT co_key(coalesce(m.company, d.name)) AS company_id, any_value(d.name) AS name, any_value(d.website) AS website, any_value(d.city) AS city, any_value(d.sector) AS sector,
       any_value(try_cast(d.founded AS INTEGER)) AS founded, any_value(d.stage) AS stage, any_value(d.one_liner) AS one_liner,
       any_value(try_cast(d.employees_min AS INTEGER)) AS employees_min, any_value(try_cast(d.employees_max AS INTEGER)) AS employees_max,
       any_value(try_cast(d.total_raised_usd AS BIGINT)) AS total_raised_usd, any_value(try_cast(d.last_round_date AS DATE)) AS last_round_date,
       any_value(try_cast(d.last_verified AS DATE)) AS last_verified, any_value(d.profile_url) AS profile_url
FROM raw.startup_directory d
LEFT JOIN raw.company_names m ON m.raw_name = d.name
GROUP BY 1;

-- Company facts and counts, before your own notes
CREATE OR REPLACE TABLE clean.company_facts AS
WITH
job_counts
AS
(
    SELECT j.company_id, COUNT(*) AS jobs_seen,
           COUNT(*) FILTER (j.status = 'ready') AS jobs_to_send,
           COUNT(*) FILTER (j.applied IS NOT NULL OR j.status IN ('applied', 'interviewing') OR j.closed_reason IN ('rejected_cv', 'rejected_interview', 'ghosted')) AS jobs_sent,
           COUNT(*) FILTER (j.status = 'interviewing') AS interviewing_now,
           COUNT(*) FILTER (j.closed_reason IN ('rejected_cv', 'rejected_interview')) AS said_no,
           max(j.applied) AS last_sent
    FROM jobs j
    GROUP BY 1
)
,
people_counts
AS
(
    SELECT p.company_id, COUNT(*) AS people_in_my_list
    FROM clean.people p
    GROUP BY 1
)
,
targets
AS
(
    SELECT n.company_id, string_agg(DISTINCT t.lists, ' ') AS target_lists, any_value(t.careers_url) AS careers_url,
           max(try_cast(t.open_roles_israel AS INTEGER)) AS open_roles_israel, max(try_cast(t.analyst_roles AS INTEGER)) AS analyst_roles
    FROM raw.target_companies t
    JOIN clean.company_names n ON n.raw_name = t.company AND n.source = 'target list'
    GROUP BY 1
)
,
known
AS
(
    SELECT n.company_id, max(try_cast(k.people AS INTEGER)) AS linkedin_people_count, max(k.checked) AS linkedin_checked
    FROM raw.know_someone k
    JOIN clean.company_names n ON n.raw_name = k.company AND n.source = 'linkedin count'
    GROUP BY 1
)
,
remote
AS
(
    SELECT DISTINCT n.company_id
    FROM raw.remote_companies r
    JOIN clean.company_names n ON n.raw_name = r.company AND n.source = 'remote list'
)
,
worked
AS
(
    SELECT DISTINCT co_key(e.name) AS company_id FROM raw.past_employers e
)
SELECT c.company_id, c.company, c.kind, c.name_note, c.sources, c.all_spellings,
       d.sector, d.city, d.stage, d.founded, d.employees_min, d.employees_max, d.total_raised_usd, d.last_round_date, d.one_liner, d.website,
       d.last_verified AS facts_checked, CASE WHEN d.company_id IS NOT NULL THEN 'same name in the directory' END AS facts_from,
       t.careers_url, t.target_lists, t.open_roles_israel, t.analyst_roles,
       r.company_id IS NOT NULL AS hires_remote_from_israel,
       w.company_id IS NOT NULL AS i_worked_there,
       coalesce(j.jobs_seen, 0) AS jobs_seen, coalesce(j.jobs_to_send, 0) AS jobs_to_send, coalesce(j.jobs_sent, 0) AS jobs_sent,
       coalesce(j.interviewing_now, 0) AS interviewing_now, coalesce(j.said_no, 0) AS said_no, j.last_sent,
       coalesce(p.people_in_my_list, 0) AS people_in_my_list, k.linkedin_people_count, k.linkedin_checked
FROM clean.companies c
LEFT JOIN clean.directory d ON d.company_id = c.company_id AND c.kind = 'employer'
LEFT JOIN targets t ON t.company_id = c.company_id
LEFT JOIN remote r ON r.company_id = c.company_id
LEFT JOIN worked w ON w.company_id = c.company_id
LEFT JOIN job_counts j ON j.company_id = c.company_id
LEFT JOIN people_counts p ON p.company_id = c.company_id
LEFT JOIN known k ON k.company_id = c.company_id;

-- Your edit tables get a line for every new company and person. Lines that exist are not touched
INSERT OR IGNORE INTO edits.companies (company_id, company) SELECT c.company_id, c.company FROM clean.companies c;
INSERT OR IGNORE INTO edits.people (person_id, person, company)
SELECT p.person_id, p.person, c.company FROM clean.people p LEFT JOIN clean.companies c ON c.company_id = p.company_id;

-- CURATED: companies. A view, so what you type in edits.companies shows at once
CREATE OR REPLACE VIEW companies AS
SELECT coalesce(e.correct_name, f.company) AS company, f.kind, e.my_tier, e.my_status, e.my_note,
       f.* EXCLUDE (company, kind)
FROM clean.company_facts f
LEFT JOIN edits.companies e ON e.company_id = f.company_id
WHERE 1=1
AND NOT coalesce(e.hide, false);

-- CURATED: people. A view, so what you type in edits.people shows at once
CREATE OR REPLACE VIEW people AS
SELECT coalesce(e.correct_name, p.person) AS person, coalesce(e.correct_company, c.company) AS company, p.role, p.person_type,
       e.how_i_know_them, coalesce(e.last_talk, try_cast(p.last_contact AS DATE)) AS last_talk, coalesce(e.next_step, p.next_step) AS next_step, coalesce(e.my_note, p.note) AS note,
       p.linkedin_url, p.connected_on, p.has_full_name, p.sources, p.person_id, p.company_id
FROM clean.people p
LEFT JOIN clean.companies c ON c.company_id = p.company_id
LEFT JOIN edits.people e ON e.person_id = p.person_id
WHERE 1=1
AND NOT coalesce(e.hide, false);

-- CURATED: recruiters only. The same people, one filter
CREATE OR REPLACE VIEW recruiters AS
SELECT p.*
FROM people p
WHERE 1=1
AND p.person_type = 'recruiter';

-- CURATED: people I know. Friends in companies, past colleagues, mentors, community and LinkedIn connections
CREATE OR REPLACE VIEW people_i_know AS
SELECT p.*
FROM people p
WHERE 1=1
AND (p.person_type IN ('past colleague', 'works there', 'mentor', 'community') OR p.connected_on IS NOT NULL);

-- Startups from the directory that are not in your companies yet
CREATE OR REPLACE VIEW companies_to_discover AS
SELECT d.name AS company, d.sector, d.city, d.stage, d.employees_min, d.employees_max, d.last_round_date, d.one_liner, d.website, d.profile_url
FROM clean.directory d
LEFT JOIN clean.companies c ON c.company_id = d.company_id
WHERE 1=1
AND c.company_id IS NULL;
