
-- 1. How many raw rows are there?
SELECT COUNT(*) FROM contacts_raw;




-- 2. Which contact IDs are repeated?
SELECT contact_id, COUNT(*) AS times
FROM contacts_raw
GROUP BY contact_id
HAVING COUNT(*) > 1;

-- 3. How many emails are blank?
SELECT COUNT(*) FROM contacts_raw
WHERE email = "";



-- 4. How many regions are badly written?
SELECT COUNT(*) FROM contacts_raw
WHERE BINARY region NOT IN ('North', 'South', 'East','West', 'Midlands');


-- 5. How many spend end with K?
SELECT COUNT(*) FROM contacts_raw
WHERE spend LIKE '%K';


-- 6. Which contacts have no real company?
SELECT c.contact_id, c.company_id
FROM contacts_clean AS c
LEFT JOIN companies AS co
       ON c.company_id = co.company_id
WHERE co.company_id IS NULL;


-- 7. How many follow ups come before the last contact?
SELECT COUNT(*) FROM contacts_raw
WHERE next_followup < last_contact;


-- 8. Which companies spend the most?
SELECT co.company_name, SUM(c.spend) AS total_Spend
FROM contacts_clean AS c
JOIN companies AS co ON c.company_id = co.company_id
GROUP BY co.company_name
ORDER BY total_Spend DESC
LIMIT 5;


-- 9. How many contacts spend above average?
SELECT COUNT(*) FROM contacts_clean
WHERE spend > (SELECT AVG(spend) FROM contacts_clean);


-- 10. How much spend sits with contacts still flagged?
SELECT SUM(c.spend) AS flagged_spend
FROM contacts_clean AS c
JOIN issue_log AS i ON c.contact_id = i.contact_id
WHERE i.action = 'flagged';