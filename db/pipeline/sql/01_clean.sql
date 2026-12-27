/* ============================================================
   Step 2. Clean: one name per company, one row per job, one row per person
   Input: raw.*, edits.*     Output: clean.*     Dialect: DuckDB
   ============================================================ */

-- Every company name we met, from every source, with the clean name it belongs to
CREATE OR REPLACE TABLE clean.company_names AS
WITH
all_names
AS
(
    SELECT json_extract_string(b.body, '$.company') AS raw_name, 'board' AS source, 1 AS priority FROM raw.board_jobs b
    UNION ALL
    SELECT t.company, 'target list', 2 FROM raw.target_companies t
    UNION ALL
    SELECT k.company, 'linkedin count', 3 FROM raw.know_someone k
    UNION ALL
    SELECT r.company, 'remote list', 4 FROM raw.remote_companies r
    UNION ALL
    SELECT r.company, 'recruiters', 5 FROM raw.board_recruiters r
    UNION ALL
    SELECT c.company, 'contacts', 6 FROM raw.contacts c
    UNION ALL
    SELECT l."Company", 'linkedin connections', 7 FROM raw.linkedin_connections l
)
,
-- count each spelling once per source
spellings
AS
(
    SELECT a.raw_name, a.source, a.priority, COUNT(*) AS times_seen
    FROM all_names a
    WHERE 1=1
    AND trim(coalesce(a.raw_name, '')) <> ''
    GROUP BY 1, 2, 3
)
,
-- the hand-made name list wins. If a name is not on it, use the rule: text in brackets is dropped
named
AS
(
    SELECT s.raw_name, s.source, s.priority, s.times_seen,
           coalesce(m.company, nullif(trim(regexp_replace(s.raw_name, '\([^)]*\)', '', 'g')), ''), s.raw_name) AS company,
           m.kind, m.note, m.company IS NOT NULL AS by_hand
    FROM spellings s
    LEFT JOIN raw.company_names m ON m.raw_name = s.raw_name
)
-- same_as in edits.companies joins two companies that are really one
SELECT n.raw_name, n.source, n.priority, n.times_seen, n.company, n.kind, n.note, n.by_hand,
       coalesce(nullif(co_key(e.same_as), ''), co_key(n.company)) AS company_id
FROM named n
LEFT JOIN edits.companies e ON e.company_id = co_key(n.company);

-- One row per company: the best spelling and what kind it is
CREATE OR REPLACE TABLE clean.companies AS
SELECT n.company_id,
       coalesce(arg_min(n.company, (n.priority, -n.times_seen, n.raw_name)) FILTER (co_key(n.company) = n.company_id),
                arg_min(n.company, (n.priority, -n.times_seen, n.raw_name))) AS company,
       coalesce(max(n.kind), 'employer') AS kind,
       max(n.note) AS name_note,
       string_agg(DISTINCT n.source, ', ' ORDER BY n.source) AS sources,
       string_agg(DISTINCT n.raw_name, ' | ' ORDER BY n.raw_name) AS all_spellings
FROM clean.company_names n
WHERE 1=1
AND n.company_id <> ''
GROUP BY 1;

-- One row per job, with your own clicks on the board merged in (same rule as the board page)
CREATE OR REPLACE TABLE clean.jobs AS
WITH
board
AS
(
    SELECT b.id, b.body AS s, c.body AS d,
           json_extract_string(b.body, '$.status') AS s_status,
           json_extract_string(c.body, '$.status') AS d_status,
           left(json_extract_string(c.body, '$.omri_action.at'), 10) AS click_day,
           json_extract_string(c.body, '$.omri_action.action') AS click
    FROM raw.board_jobs b
    LEFT JOIN raw.board_clicks c ON c.id = b.id
)
,
-- does the click win over the board file?
picked
AS
(
    SELECT b.*,
           b.click IS NOT NULL
           AND NOT ((status_rank(b.s_status) > status_rank(b.d_status) AND (b.s_status <> 'applied' OR coalesce(json_extract_string(b.s, '$.applied'), '') >= coalesce(b.click_day, '')))
                 OR (coalesce(json_extract_string(b.s, '$.updated'), '') > coalesce(b.click_day, '') AND b.s_status = b.d_status)) AS click_wins
    FROM board b
)
,
-- read the fields once, from the side that won
fields
AS
(
    SELECT p.id,
           json_extract_string(p.s, '$.company') AS company_as_posted,
           json_extract_string(p.s, '$.title') AS title,
           p.click,
           CASE WHEN p.click_wins THEN p.d_status ELSE p.s_status END AS status0,
           CASE WHEN p.click_wins THEN coalesce(json_extract_string(p.d, '$.applied'), json_extract_string(p.s, '$.applied')) ELSE json_extract_string(p.s, '$.applied') END AS applied0,
           CASE WHEN p.click_wins THEN coalesce(json_extract_string(p.d, '$.closed'), json_extract_string(p.s, '$.closed')) ELSE json_extract_string(p.s, '$.closed') END AS closed0,
           CASE WHEN p.click_wins THEN coalesce(json_extract_string(p.d, '$.closed_reason'), json_extract_string(p.s, '$.closed_reason')) ELSE json_extract_string(p.s, '$.closed_reason') END AS reason0,
           CASE WHEN p.click_wins THEN coalesce(json_extract_string(p.d, '$.route'), json_extract_string(p.s, '$.route')) ELSE json_extract_string(p.s, '$.route') END AS route,
           p.s
    FROM picked p
)
SELECT f.id, n.company_id, c.company, f.company_as_posted, f.title,
       CASE WHEN f.status0 = 'ready' AND w.name IS NOT NULL AND coalesce(f.click, '') <> 'ready' THEN 'parked' ELSE f.status0 END AS status,
       CASE WHEN f.status0 = 'ready' AND w.name IS NOT NULL AND coalesce(f.click, '') <> 'ready' THEN 'past_employer' ELSE f.reason0 END AS closed_reason,
       try_cast(regexp_extract(json_extract_string(f.s, '$.fit'), '^(\d+)', 1) AS INTEGER) AS fit_score,
       nullif(regexp_extract(json_extract_string(f.s, '$.fit'), '^\d+ +(\S+)', 1), '') AS fit_label,
       try_cast(json_extract_string(f.s, '$.align.score') AS DOUBLE) AS cv_match,
       try_cast(json_extract_string(f.s, '$.align.ceiling') AS DOUBLE) AS cv_ceiling,
       json_extract_string(f.s, '$.hist.tag') AS history_tag,
       json_extract_string(f.s, '$.source') AS source,
       try_cast(f.applied0 AS DATE) AS applied,
       try_cast(f.closed0 AS DATE) AS closed,
       try_cast(left(json_extract_string(f.s, '$.updated'), 10) AS DATE) AS updated,
       json_extract_string(f.s, '$.link') AS link,
       try_cast(json_extract_string(f.s, '$.posted') AS DATE) AS posted,
       try_cast(json_extract_string(f.s, '$.live_checked') AS TIMESTAMP) AS live_checked,
       f.route,
       json_extract_string(f.s, '$.onepager.kind') AS one_pager,
       json_extract_string(f.s, '$.next') AS next_step,
       f.s AS body
FROM fields f
LEFT JOIN (SELECT DISTINCT raw_name, company_id FROM clean.company_names WHERE 1=1 AND source = 'board') n ON n.raw_name = f.company_as_posted
LEFT JOIN clean.companies c ON c.company_id = n.company_id
LEFT JOIN (SELECT j.company AS nm, any_value(e.name) AS name FROM (SELECT DISTINCT json_extract_string(body, '$.company') AS company FROM raw.board_jobs) j
           JOIN raw.past_employers e ON contains(co_key(j.company), co_key(e.match_key)) GROUP BY 1) w ON w.nm = f.company_as_posted;

-- Every person we met, from every source
CREATE OR REPLACE TABLE clean.people_all AS
WITH
all_people
AS
(
    SELECT c.name, c.company AS raw_company, c.role, c.person_type, c.note, NULL AS linkedin_url, NULL AS connected_on, NULL AS last_contact, NULL AS next_step, coalesce(c.source, 'contacts') AS source, 1 AS priority
    FROM raw.contacts c
    UNION ALL
    SELECT r.name, r.company, r.role, 'recruiter', NULL, r.profile, NULL, r.last, r.next, 'recruiters list', 2
    FROM raw.board_recruiters r
    UNION ALL
    SELECT concat_ws(' ', l."First Name", l."Last Name"), l."Company", l."Position", 'connection', NULL, l."URL", l."Connected On", NULL, NULL, 'linkedin connections', 3
    FROM raw.linkedin_connections l
)
-- a full name at one company is one person. A first name alone is one person only at the same company and role
SELECT a.*, person_key(a.name) AS name_key,
       coalesce(n.company_id, co_key(a.raw_company)) AS company_id,
       strlen(trim(regexp_replace(a.name, '\([^)]*\)', '', 'g'))) - strlen(replace(trim(regexp_replace(a.name, '\([^)]*\)', '', 'g')), ' ', '')) > 0 AS has_full_name
FROM all_people a
LEFT JOIN (SELECT raw_name, any_value(company_id) AS company_id FROM clean.company_names GROUP BY 1) n ON n.raw_name = a.raw_company
WHERE 1=1
AND trim(coalesce(a.name, '')) <> '';

-- One row per person
CREATE OR REPLACE TABLE clean.people AS
WITH
keyed
AS
(
    SELECT p.*, p.name_key || '@' || CASE WHEN p.has_full_name THEN coalesce(nullif(p.company_id, ''), 'none') ELSE coalesce(nullif(p.company_id, ''), 'none') || ':' || person_key(p.role) END AS person_id
    FROM clean.people_all p
)
SELECT k.person_id,
       arg_min(k.name, k.priority) AS person,
       any_value(nullif(k.company_id, '')) AS company_id,
       arg_min(k.role, k.priority) AS role,
       arg_min(k.person_type, k.priority) AS person_type,
       max(k.linkedin_url) AS linkedin_url,
       max(k.connected_on) AS connected_on,
       max(k.last_contact) AS last_contact,
       max(k.next_step) AS next_step,
       max(k.note) AS note,
       bool_or(k.has_full_name) AS has_full_name,
       string_agg(DISTINCT k.source, ', ' ORDER BY k.source) AS sources
FROM keyed k
GROUP BY 1;
