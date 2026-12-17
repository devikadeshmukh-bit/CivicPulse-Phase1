-- Add the three approved priority levels.
INSERT INTO dim_priority (priority_id, priority_name)
VALUES
    (1, 'P1'),
    (2, 'P2'),
    (3, 'P3')
ON CONFLICT DO NOTHING;

-- Create the approved category mapping.
CREATE OR REPLACE VIEW r16_category_priority_staging AS
SELECT
    c.category_id,
    c.category_name,

    CASE
        WHEN UPPER(TRIM(c.category_name)) LIKE '%LIFT%'
          OR UPPER(TRIM(c.category_name)) LIKE '%FLOOD%'
          OR UPPER(TRIM(c.category_name)) LIKE '%FIRE ALARM%'
          OR UPPER(TRIM(c.category_name)) = 'POWER FAILURE'
          OR UPPER(TRIM(c.category_name)) =
             'ELECTRICAL - NO POWER IN FLAT'
        THEN 1

        WHEN UPPER(TRIM(c.category_name)) LIKE '%PLUMBING%'
          OR UPPER(TRIM(c.category_name)) LIKE '%ELECTRICAL%'
          OR UPPER(TRIM(c.category_name)) LIKE '%INTERCOM%'
          OR UPPER(TRIM(c.category_name)) LIKE '%MCB TRIPPING%'
          OR UPPER(TRIM(c.category_name)) LIKE '%SEEPAGE%'
          OR UPPER(TRIM(c.category_name)) LIKE '%TAP LEAK%'
        THEN 2

        ELSE 3
    END AS priority_id,

    CASE
        WHEN UPPER(TRIM(c.category_name)) LIKE '%LIFT%'
          OR UPPER(TRIM(c.category_name)) LIKE '%FLOOD%'
          OR UPPER(TRIM(c.category_name)) LIKE '%FIRE ALARM%'
          OR UPPER(TRIM(c.category_name)) = 'POWER FAILURE'
          OR UPPER(TRIM(c.category_name)) =
             'ELECTRICAL - NO POWER IN FLAT'
        THEN 'P1'

        WHEN UPPER(TRIM(c.category_name)) LIKE '%PLUMBING%'
          OR UPPER(TRIM(c.category_name)) LIKE '%ELECTRICAL%'
          OR UPPER(TRIM(c.category_name)) LIKE '%INTERCOM%'
          OR UPPER(TRIM(c.category_name)) LIKE '%MCB TRIPPING%'
          OR UPPER(TRIM(c.category_name)) LIKE '%SEEPAGE%'
          OR UPPER(TRIM(c.category_name)) LIKE '%TAP LEAK%'
        THEN 'P2'

        ELSE 'P3'
    END AS priority_name,

    'CONFIRMED_CLIENT_MAPPING' AS mapping_status

FROM dim_category c;

-- Assign approved priorities to fact requests.
UPDATE fact_requests AS f
SET priority_id = m.priority_id
FROM r16_category_priority_staging AS m
WHERE f.category_id = m.category_id;