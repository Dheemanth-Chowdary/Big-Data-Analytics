-- Module 2: remove old case versions, deleted cases and repeated reports, then
-- write one line per report: primaryid <tab> medicine|medicine <tab> reaction|reaction
SET job.name 'MediAlert cleaning';
SET default_parallel 2;

-- FAERS separates columns with a dollar sign, which is character 24 in hexadecimal.
demo_raw = LOAD '$ROOT/raw/demo' USING PigStorage('\\x24');
demo_all = FOREACH demo_raw GENERATE (chararray)$0 AS pid, (chararray)$1 AS caseid,
             (int)$2 AS version, (chararray)$4 AS event_dt, (chararray)$7 AS fda_dt,
             (chararray)$13 AS age, (chararray)$16 AS sex, (chararray)$24 AS country;
demo     = FILTER demo_all BY pid IS NOT NULL AND pid != 'primaryid';

-- Step 1: keep only the latest version of each case.
by_case = GROUP demo BY caseid;
latest  = FOREACH by_case {
            newest = ORDER demo BY version DESC, fda_dt DESC, pid DESC;
            one = LIMIT newest 1;
            GENERATE FLATTEN(one);
          };
latest  = FOREACH latest GENERATE $0 AS pid, $1 AS caseid, $3 AS event_dt,
            $5 AS age, $6 AS sex, $7 AS country;

-- Step 2: remove cases that the FDA has deleted.
deleted_raw = LOAD '$ROOT/raw/deleted' AS (line:chararray);
deleted = FOREACH deleted_raw GENERATE TRIM(line) AS caseid;
deleted = FILTER deleted BY SIZE(caseid) > 0;
deleted = DISTINCT deleted;
marked  = JOIN latest BY caseid LEFT OUTER, deleted BY caseid;
kept    = FILTER marked BY deleted::caseid IS NULL;
kept    = FOREACH kept GENERATE latest::pid AS pid, event_dt AS event_dt,
            age AS age, sex AS sex, country AS country;

-- Step 3: replace typed medicine names with generic names from the Sqoop table.
drug_raw = LOAD '$ROOT/raw/drug' USING PigStorage('\\x24');
drug_all = FOREACH drug_raw GENERATE (chararray)$0 AS pid, UPPER(TRIM((chararray)$4)) AS raw_name;
names    = LOAD '$ROOT/medicine_names' USING PigStorage('\t')
             AS (id:int, raw_name:chararray, generic:chararray);
matched  = JOIN drug_all BY raw_name, names BY raw_name USING 'replicated';
meds     = FOREACH matched GENERATE drug_all::pid AS pid, names::generic AS med;
meds     = DISTINCT meds;

reac_raw = LOAD '$ROOT/raw/reac' USING PigStorage('\\x24');
reac     = FOREACH reac_raw GENERATE (chararray)$0 AS pid, UPPER(TRIM((chararray)$2)) AS pt;
reac     = FILTER reac BY pid != 'primaryid' AND pt IS NOT NULL AND SIZE(pt) > 0;
reac     = DISTINCT reac;

-- Step 4: join everything into one line per report.
together = COGROUP kept BY pid, meds BY pid, reac BY pid;
together = FILTER together BY NOT IsEmpty(kept) AND NOT IsEmpty(meds) AND NOT IsEmpty(reac);
reports  = FOREACH together {
             m = ORDER meds BY med;
             r = ORDER reac BY pt;
             GENERATE group AS pid,
                      FLATTEN(kept.(event_dt, age, sex, country)) AS (event_dt, age, sex, country),
                      COUNT(meds) AS n_med, COUNT(reac) AS n_reac,
                      BagToString(m.med, '|') AS med_list, BagToString(r.pt, '|') AS reac_list;
           };

-- Step 5: leave out very long reports. When a report lists many medicines and many
-- reactions, nobody can tell which pair matters, and one such patient creates many false pairs.
short_reports = FILTER reports BY n_med <= $MAX_MEDICINES AND n_reac <= $MAX_REACTIONS;

-- Step 6: the same event is often sent several times. Keep one report when
--   (a) 2 or more medicines and 3 or more reactions are all identical, or
--   (b) the full event date, age, sex, country, medicines and reactions are all identical.
SPLIT short_reports INTO long_match IF (n_med >= 2 AND n_reac >= 3),
      date_match IF ((n_med < 2 OR n_reac < 3) AND event_dt IS NOT NULL
        AND SIZE(event_dt) == 8 AND age IS NOT NULL AND sex IS NOT NULL),
      no_match IF ((n_med < 2 OR n_reac < 3) AND (event_dt IS NULL
        OR SIZE(event_dt) != 8 OR age IS NULL OR sex IS NULL));
g1 = GROUP long_match BY (med_list, reac_list);
u1 = FOREACH g1 GENERATE MIN(long_match.pid) AS pid, group.med_list AS med_list, group.reac_list AS reac_list;
g2 = GROUP date_match BY (event_dt, age, sex, country, med_list, reac_list);
u2 = FOREACH g2 GENERATE MIN(date_match.pid) AS pid, group.med_list AS med_list, group.reac_list AS reac_list;
u3 = FOREACH no_match GENERATE pid, med_list, reac_list;
clean = UNION u1, u2, u3;
STORE clean INTO '$ROOT/clean' USING PigStorage('\t');

-- Counts for the report.
c1 = FOREACH (GROUP demo ALL)    GENERATE 'reports_before_cleaning', COUNT(demo);
c2 = FOREACH (GROUP latest ALL)  GENERATE 'after_latest_version_only', COUNT(latest);
c3 = FOREACH (GROUP kept ALL)    GENERATE 'after_deleted_cases_removed', COUNT(kept);
c4 = FOREACH (GROUP reports ALL) GENERATE 'reports_with_studied_medicines', COUNT(reports);
c5 = FOREACH (GROUP short_reports ALL) GENERATE 'after_long_reports_removed', COUNT(short_reports);
c6 = FOREACH (GROUP clean ALL)   GENERATE 'clean_reports', COUNT(clean);
STORE c1 INTO '$ROOT/clean_stats/1';
STORE c2 INTO '$ROOT/clean_stats/2';
STORE c3 INTO '$ROOT/clean_stats/3';
STORE c4 INTO '$ROOT/clean_stats/4';
STORE c5 INTO '$ROOT/clean_stats/5';
STORE c6 INTO '$ROOT/clean_stats/6';
