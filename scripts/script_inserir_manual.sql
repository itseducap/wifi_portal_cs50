use portal_wifi;

INSERT INTO user_account (email, password, phone, tos_accepted_at, is_active, metadata) 
VALUES ("tarugoalimentos@gmail.com", "$argon2id$v=19$m=65536,t=3,p=4$j8hTc94bZwPLWA9ygRw8+w$Xf9qnmtkouZ1saNgmjB5l0WoMw1Ug5CMKHWi4SfjM/Y", "+5561999867048", "2026-08-17 22:11:59", True, '{"connection": "secure"}');

INSERT INTO leads (name, phone, email, user_id) 
VALUES ("Joao", "+5561999856976", "daniel@gmail.com", 1);

INSERT INTO visit (ssid, mac, tos_accepted_at, metadata, lead_id) 
VALUES ("La Fleur - WiFi", "AA:BB:CC:DD:EE:FF", "2026-08-20 18:35:57", '{"connection": "secure"}', 1);

UPDATE user_account SET is_active = True WHERE user_account.id = 1; 

SELECT * FROM user_account;

SELECT * FROM leads;

SELECT * FROM visit;

DROP TABLE IF EXISTS visit, leads;

delete from user_account where id = 1;
