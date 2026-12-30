/* ============================================================
   Step 0. Shelves, name rules and the tables that keep history
   Dialect: DuckDB. Safe to run again: nothing here deletes data.
   ============================================================ */
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS clean;
CREATE SCHEMA IF NOT EXISTS edits;
CREATE SCHEMA IF NOT EXISTS ops;

-- One spelling for a company name: "Brightmoor Insurance Ltd. (client)" and "brightmoor insurance" give the same key
CREATE OR REPLACE MACRO co_key(s) AS
    regexp_replace(
      regexp_replace(
        regexp_replace(replace(lower(coalesce(s, '')), '&', ' and '), '\([^)]*\)', ' ', 'g'),
        '\b(ltd|inc|llc|gmbh|corp|pvt)\b\.?', ' ', 'g'),
      '[^\p{L}\p{N}]', '', 'g');

-- One spelling for a person name
CREATE OR REPLACE MACRO person_key(s) AS regexp_replace(regexp_replace(lower(coalesce(s, '')), '\([^)]*\)', ' ', 'g'), '[^\p{L}\p{N}]', '', 'g');

-- The order of a job's life. A higher number wins when two sources disagree
CREATE OR REPLACE MACRO status_rank(s) AS CASE s WHEN 'applied' THEN 1 WHEN 'interviewing' THEN 2 WHEN 'closed' THEN 3 ELSE 0 END;

-- YOUR tables. Type in them. A new run adds new rows and never changes yours
CREATE TABLE IF NOT EXISTS edits.companies (company_id VARCHAR PRIMARY KEY, company VARCHAR, my_tier VARCHAR, my_status VARCHAR, my_note VARCHAR,
    correct_name VARCHAR, same_as VARCHAR, hide BOOLEAN);
CREATE TABLE IF NOT EXISTS edits.people (person_id VARCHAR PRIMARY KEY, person VARCHAR, company VARCHAR, how_i_know_them VARCHAR, last_talk DATE, next_step VARCHAR,
    my_note VARCHAR, correct_name VARCHAR, correct_company VARCHAR, hide BOOLEAN);

-- History: what was loaded, and every change of a job's status
CREATE TABLE IF NOT EXISTS ops.load_log (load_id VARCHAR, loaded_at TIMESTAMP, raw_table VARCHAR, file_name VARCHAR, file_sha256 VARCHAR, row_count INTEGER);
CREATE TABLE IF NOT EXISTS job_status_history (job_id VARCHAR, status VARCHAR, seen_from TIMESTAMP, load_id VARCHAR);
