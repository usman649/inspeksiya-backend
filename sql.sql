-- For region list
WITH cam_agg AS (SELECT facility_id, SUM(channel) as total_ch
                 FROM device_camera
                 WHERE is_active = TRUE
                 GROUP BY facility_id),
     vpn_agg AS (SELECT cv.facility_id, COUNT(cvu.id) as total_url
                 FROM device_cameravpn cv
                          JOIN device_cameravpnurl cvu ON cv.id = cvu.camera_vpn_id
                 WHERE cv.is_active = TRUE
                 GROUP BY cv.facility_id),
     facility_stats AS (SELECT f.region_id,
                               COUNT(*)                        AS fac_count,
                               SUM(COALESCE(cam.total_ch, 0))  AS cam_count,
                               SUM(COALESCE(vpn.total_url, 0)) AS vpn_count
                        FROM object_facility f
                                 LEFT JOIN cam_agg cam ON f.id = cam.facility_id
                                 LEFT JOIN vpn_agg vpn ON f.id = vpn.facility_id
                        WHERE f.facility_application_type = 'facility'
                          AND f.status IN ('in_process', 'freezed', 'stopped')
                        GROUP BY f.region_id)
SELECT r.id,
       r.name,
       r.region_choices,
       COALESCE(fs.fac_count, 0) AS facility_quantity,
       COALESCE(fs.cam_count, 0) AS camera_quantity,
       COALESCE(fs.vpn_count, 0) AS camera_vpn_quantity
FROM object_region r
         LEFT JOIN facility_stats fs ON r.id = fs.region_id
ORDER BY r.id;

-- For totals
WITH active_facilities AS (SELECT id
                           FROM object_facility
                           WHERE facility_application_type = 'facility'
                             AND status IN ('in_process', 'freezed', 'stopped')),
     facilities_with_physical_cameras AS (SELECT DISTINCT facility_id
                                          FROM device_camera
                                          WHERE is_active = TRUE),
     facilities_with_vpn_cameras AS (SELECT DISTINCT cv.facility_id
                                     FROM device_cameravpn cv
                                              INNER JOIN device_cameravpnurl cvu ON cv.id = cvu.camera_vpn_id
                                     WHERE cv.is_active = TRUE),
     all_facilities_with_cameras AS (SELECT facility_id
                                     FROM facilities_with_physical_cameras
                                     UNION
                                     SELECT facility_id
                                     FROM facilities_with_vpn_cameras)
SELECT (SELECT COUNT(*) FROM active_facilities),
       (SELECT COUNT(*)
        FROM active_facilities af
        WHERE EXISTS (SELECT 1 FROM all_facilities_with_cameras c WHERE c.facility_id = af.id)),
       (SELECT COUNT(*) FROM device_camera),
       (SELECT COUNT(*) FROM device_cameravpnurl);