-- Seed data for Customer Support Ticket System

-- 1. Insert Customers
INSERT INTO customer (id, name, email) VALUES 
(1, 'Rahul Sharma', 'rahul.sharma@example.com'),
(2, 'Anjali Patel', 'anjali.patel@example.com'),
(3, 'Vikram Singh', 'vikram.singh@example.com'),
(4, 'Sneha Rao', 'sneha.rao@example.com'),
(5, 'Kiran Das', 'kiran.das@example.com'),
(6, 'Meena Joshi', 'meena.joshi@example.com'),
(7, 'Rohit Mehta', 'rohit.mehta@example.com'),
(8, 'Neha Kapoor', 'neha.kapoor@example.com');

ALTER TABLE customer ALTER COLUMN id RESTART WITH 9;

-- 2. Insert Agents
INSERT INTO agent (id, name, email) VALUES 
(1, 'Priya Reddy', 'priya.reddy@support.com'),
(2, 'Arjun Kumar', 'arjun.kumar@support.com'),
(3, 'Rahul Verma', 'rahul.verma@support.com');

ALTER TABLE agent ALTER COLUMN id RESTART WITH 4;

-- 3. Insert the 8 Custom Example Tickets
INSERT INTO ticket (id, title, description, status, priority, customer_id, agent_id, created_at, updated_at) VALUES 
(101, 'Laptop Wi-Fi Issue', 'Unable to connect the laptop to the office Wi-Fi.', 'OPEN', 'HIGH', 1, NULL, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(102, 'Password Reset', 'Unable to log in and requires a password reset.', 'ASSIGNED', 'MEDIUM', 2, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(103, 'Application Not Opening', 'Internal application closes immediately after opening.', 'IN_PROGRESS', 'HIGH', 3, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(104, 'Email Access Issue', 'Unable to access the company email account.', 'IN_PROGRESS', 'HIGH', 4, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(105, 'Software Installation', 'Requires installation of approved software.', 'RESOLVED', 'LOW', 5, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(106, 'Printer Issue', 'Office printer is not printing documents correctly.', 'RESOLVED', 'MEDIUM', 6, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(107, 'VPN Connection Problem', 'Unable to establish a VPN connection.', 'CLOSED', 'HIGH', 7, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
(108, 'Application Access', 'Requires access permission for an internal application.', 'CLOSED', 'MEDIUM', 8, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);

ALTER TABLE ticket ALTER COLUMN id RESTART WITH 109;
