-- ==========================================================================
-- Database Script Deliverable - Customer Support Ticket System
-- Compatible with PostgreSQL and MySQL
-- ==========================================================================

-- --------------------------------------------------------------------------
-- 1. Table Creation DDL (Data Definition Language)
-- --------------------------------------------------------------------------

-- Drop tables in order of dependency to avoid foreign key violations
DROP TABLE IF EXISTS ticket;
DROP TABLE IF EXISTS agent;
DROP TABLE IF EXISTS customer;

-- Create Customer Table
CREATE TABLE customer (
    id BIGSERIAL PRIMARY KEY, -- 'BIGINT AUTO_INCREMENT' for MySQL
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

-- Create Agent Table
CREATE TABLE agent (
    id BIGSERIAL PRIMARY KEY, -- 'BIGINT AUTO_INCREMENT' for MySQL
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

-- Create Ticket Table
CREATE TABLE ticket (
    id BIGSERIAL PRIMARY KEY, -- 'BIGINT AUTO_INCREMENT' for MySQL
    title VARCHAR(150) NOT NULL,
    description VARCHAR(2000) NOT NULL,
    status VARCHAR(50) NOT NULL,     -- Allowed values: OPEN, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED
    priority VARCHAR(50) NOT NULL,   -- Allowed values: LOW, MEDIUM, HIGH, CRITICAL
    customer_id BIGINT NOT NULL,
    agent_id BIGINT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_ticket_customer FOREIGN KEY (customer_id) REFERENCES customer(id) ON DELETE CASCADE,
    CONSTRAINT fk_ticket_agent FOREIGN KEY (agent_id) REFERENCES agent(id) ON DELETE SET NULL
);

-- --------------------------------------------------------------------------
-- 2. Mock Data Insertion DML (Data Manipulation Language)
-- --------------------------------------------------------------------------

-- Insert Customer Records
INSERT INTO customer (id, name, email) VALUES 
(1, 'Rahul Sharma', 'rahul.sharma@example.com'),
(2, 'Anjali Patel', 'anjali.patel@example.com'),
(3, 'Vikram Singh', 'vikram.singh@example.com'),
(4, 'Sneha Rao', 'sneha.rao@example.com'),
(5, 'Kiran Das', 'kiran.das@example.com'),
(6, 'Meena Joshi', 'meena.joshi@example.com'),
(7, 'Rohit Mehta', 'rohit.mehta@example.com'),
(8, 'Neha Kapoor', 'neha.kapoor@example.com');

-- Insert Agent Records
INSERT INTO agent (id, name, email) VALUES 
(1, 'Priya Reddy', 'priya.reddy@support.com'),
(2, 'Arjun Kumar', 'arjun.kumar@support.com'),
(3, 'Rahul Verma', 'rahul.verma@support.com');

-- Insert Sample Ticket Records
INSERT INTO ticket (id, title, description, status, priority, customer_id, agent_id) VALUES 
(101, 'Laptop Wi-Fi Issue', 'Unable to connect the laptop to the office Wi-Fi.', 'OPEN', 'HIGH', 1, NULL),
(102, 'Password Reset', 'Unable to log in and requires a password reset.', 'ASSIGNED', 'MEDIUM', 2, 2),
(103, 'Application Not Opening', 'Internal application closes immediately after opening.', 'IN_PROGRESS', 'HIGH', 3, 1),
(104, 'Email Access Issue', 'Unable to access the company email account.', 'IN_PROGRESS', 'HIGH', 4, 3),
(105, 'Software Installation', 'Requires installation of approved software.', 'RESOLVED', 'LOW', 5, 2),
(106, 'Printer Issue', 'Office printer is not printing documents correctly.', 'RESOLVED', 'MEDIUM', 6, 3),
(107, 'VPN Connection Problem', 'Unable to establish a VPN connection.', 'CLOSED', 'HIGH', 7, 1),
(108, 'Application Access', 'Requires access permission for an internal application.', 'CLOSED', 'MEDIUM', 8, 2);


-- --------------------------------------------------------------------------
-- 3. SQL Tasks & Queries
-- --------------------------------------------------------------------------

-- TASK A: Tickets by priority
-- Explanation: Orders tickets from highest severity (CRITICAL) to lowest (LOW) using an ANSI SQL CASE expression.
SELECT id, title, priority, status 
FROM ticket 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC;


-- TASK B: Tickets by agent
-- Explanation: Selects tickets assigned to a specific agent (e.g. agent ID = 2) or lists all tickets grouped by agent names.
-- Option 1: Retrieve tickets for a specific agent (e.g. Arjun Kumar - ID 2)
SELECT * FROM ticket 
WHERE agent_id = 2;

-- Option 2: List all tickets showing agent names (including unassigned) ordered by agent
SELECT a.name AS agent_name, t.id AS ticket_id, t.title, t.status 
FROM ticket t
LEFT JOIN agent a ON t.agent_id = a.id
ORDER BY a.name NULLS FIRST; -- 'NULLS FIRST' places unassigned tickets at the top


-- TASK C: Open tickets
-- Explanation: Selects all tickets with status set to 'OPEN'.
SELECT * FROM ticket 
WHERE status = 'OPEN';


-- TASK D: Average tickets per agent
-- Explanation: To compute this accurately, we must group tickets by agent (using LEFT JOIN so agents with 0 tickets are included in the average), 
-- count them, and then compute the mathematical average (AVG) using a nested subquery.
SELECT ROUND(AVG(ticket_count), 2) AS average_tickets_per_agent
FROM (
    SELECT a.id, COUNT(t.id) AS ticket_count
    FROM agent a
    LEFT JOIN ticket t ON a.id = t.agent_id
    GROUP BY a.id
) AS agent_ticket_counts;


-- TASK E: Highest-priority unresolved tickets
-- Explanation: Unresolved tickets are those in 'OPEN', 'ASSIGNED', or 'IN_PROGRESS' status (not RESOLVED or CLOSED). 
-- We retrieve these and sort them by priority severity (CRITICAL first, then HIGH).
SELECT id, title, priority, status, agent_id 
FROM ticket 
WHERE status NOT IN ('RESOLVED', 'CLOSED') 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC, created_at ASC; -- Secondary sort by age of the ticket (oldest unresolved first)
