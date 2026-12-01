CREATE DATABASE IF NOT EXISTS raw          CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE DATABASE IF NOT EXISTS oltp_lab     CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE DATABASE IF NOT EXISTS analytics_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- lab_user est créé par l'image (MYSQL_USER). dlt crée aussi raw_staging, dbt crée analytics_dev_* :
-- on accorde donc les droits par motif de nom.
GRANT ALL PRIVILEGES ON `raw%`.*       TO 'lab_user'@'%';
GRANT ALL PRIVILEGES ON `analytics%`.* TO 'lab_user'@'%';
GRANT ALL PRIVILEGES ON `oltp_lab`.*   TO 'lab_user'@'%';
GRANT FILE ON *.* TO 'lab_user'@'%';   -- pour LOAD DATA INFILE au jour 2