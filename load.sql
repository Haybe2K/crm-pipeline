-- Makes the crm database and loads the four CSV files.
-- Safe to run again, because it deletes the old copy first.

DROP DATABASE IF EXISTS crm;
CREATE DATABASE crm;
USE crm;

CREATE TABLE companies (
    company_id   VARCHAR(10) PRIMARY KEY,
    company_name VARCHAR(100)
);

-- Everything is text here, because the raw data still has errors in it.
-- There is no primary key, because some contacts are repeated.
CREATE TABLE contacts_raw (
    contact_id    VARCHAR(10),
    name          VARCHAR(100),
    email         VARCHAR(100),
    company_id    VARCHAR(10),
    region        VARCHAR(20),
    spend         VARCHAR(20),
    last_contact  VARCHAR(10),
    next_followup VARCHAR(10)
);

-- The clean data has proper types, so MySQL refuses bad values.
CREATE TABLE contacts_clean (
    contact_id    VARCHAR(10) PRIMARY KEY,
    name          VARCHAR(100),
    email         VARCHAR(100),
    company_id    VARCHAR(10),
    region        VARCHAR(20),
    spend         INT,
    last_contact  DATE,
    next_followup DATE
);

CREATE TABLE issue_log (
    contact_id  VARCHAR(10),
    column_name VARCHAR(30),
    action      VARCHAR(10)
);

-- make_data.py ends its lines the Windows way (\r\n). pandas on a Mac uses \n.
LOAD DATA INFILE '/var/lib/mysql-files/companies.csv' INTO TABLE companies
    FIELDS TERMINATED BY ',' LINES TERMINATED BY '\r\n' IGNORE 1 LINES;

LOAD DATA INFILE '/var/lib/mysql-files/contacts.csv' INTO TABLE contacts_raw
    FIELDS TERMINATED BY ',' LINES TERMINATED BY '\r\n' IGNORE 1 LINES;

LOAD DATA INFILE '/var/lib/mysql-files/contacts_clean.csv' INTO TABLE contacts_clean
    FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA INFILE '/var/lib/mysql-files/issue_log.csv' INTO TABLE issue_log
    FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' IGNORE 1 LINES;

SELECT 'companies' AS table_name, COUNT(*) AS row_total FROM companies
UNION ALL SELECT 'contacts_raw', COUNT(*) FROM contacts_raw
UNION ALL SELECT 'contacts_clean', COUNT(*) FROM contacts_clean
UNION ALL SELECT 'issue_log', COUNT(*) FROM issue_log;
