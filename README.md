# Customer Support Ticket System

A self-contained Customer Support Ticket System built with **Java (Spring Boot)**, **SQL (JPA / Hibernate / H2)**, and a dynamic **HTML5/CSS3/JavaScript** single-page frontend.

---

## 1. Quick Start & Execution Guide

Because this project is designed to be completely portable, **you do not need Java or Maven pre-installed on your computer**. The included scripts will automatically download a portable OpenJDK 17 and Maven to a local `.tools` folder to build and run the application.

### Step 1: Initialize and Run the Server
Open a Windows PowerShell terminal, navigate to the project directory, and execute the launcher script:
```powershell
./run.ps1
```
*(This script checks for the local environment, downloads OpenJDK/Maven if missing, compiles the code, executes JUnit tests, and launches the web server at port `8080`.)*

### Step 2: Access the Application
* **Web Dashboard UI**: Open your browser and navigate to: [http://localhost:8080/](http://localhost:8080/)
* **Database Inspection Panel (H2 Console)**: Access the database manager at: [http://localhost:8080/h2-console](http://localhost:8080/h2-console)
  * **Driver Class**: `org.h2.Driver`
  * **JDBC URL**: `jdbc:h2:mem:ticketdb`
  * **User Name**: `sa`
  * **Password**: *(leave blank)*

---

## 2. Architecture & Design Patterns

The project follows a standard **layered enterprise architecture** pattern, splitting concerns into distinct layers:

```
[ Web UI (HTML/CSS/JS) ] 
       │ (HTTP Fetch REST Requests)
       ▼
[ Controller Layer (REST Controllers) ]  <-- Translates JSON/URL requests to Java objects
       │
       ▼
[ Service Layer (Business Logic) ]       <-- Enforces status transitions and validations
       │
       ▼
[ Repository Layer (Spring Data JPA) ]    <-- Performs database CRUD queries using Hibernate
       │
       ▼
[ Database Layer (H2 Mem DB) ]           <-- Physical tables storage
```

### Core Design Patterns Utilized:
* **Controller-Service-Repository Pattern**: Separates API routing (Controllers), business rules (Services), and database interactions (Repositories).
* **Data Transfer Objects (DTO)**: Encapsulates incoming JSON payloads (e.g. `TicketRequest`) to isolate API models from actual database structures.
* **Global Exception Handling (@ControllerAdvice)**: Intercepts custom runtime exceptions (like `InvalidTransitionException`) and validation errors, formatting them into clear JSON responses for the frontend.
* **JPA Audit Lifecycle Hooks**: Utilizes `@PrePersist` and `@PreUpdate` to automatically inject and update timestamps on records.

---

## 3. Database Schema Design

The system models three core entities: **Customer**, **Agent**, and **Ticket**.

```mermaid
erDiagram
    CUSTOMER ||--o{ TICKET : "files"
    AGENT ||--o{ TICKET : "handles"
    
    CUSTOMER {
        bigint id PK
        varchar name "NOT NULL"
        varchar email "UNIQUE, NOT NULL"
    }
    
    AGENT {
        bigint id PK
        varchar name "NOT NULL"
        varchar email "UNIQUE, NOT NULL"
    }
    
    TICKET {
        bigint id PK
        varchar title "NOT NULL"
        varchar description "NOT NULL"
        varchar status "NOT NULL"
        varchar priority "NOT NULL"
        bigint customer_id FK "NOT NULL"
        bigint agent_id FK "NULL"
        timestamp created_at "NOT NULL"
        timestamp updated_at "NOT NULL"
    }
```

* **Customer**: Represents the client who creates a ticket. Has a one-to-many relationship with tickets.
* **Agent**: Represents the support staff assigned to solve a ticket. Has a one-to-many relationship with tickets.
* **Ticket**: Represents the customer's request. Contains foreign keys to customer and agent tables.

---

## 4. Ticket Status Workflow & Business Rules

The application enforces a strict ticket life-cycle workflow:

```
[ OPEN ] ──(Assign Agent)──> [ ASSIGNED ] ──(Start Work)──> [ IN_PROGRESS ] ──(Resolve)──> [ RESOLVED ] ──(Close)──> [ CLOSED ]
```

### Dynamic Transition Validation Rules:
1. **Creation**: A ticket starts in `OPEN` status.
2. **Assignment**: Assigning an agent transitions `OPEN` to `ASSIGNED`. Reassignment to a different agent keeps the status in `ASSIGNED`.
3. **In Progress**: Transitioning to `IN_PROGRESS` (handled via `/api/tickets/{id}/status?status=IN_PROGRESS`) is allowed only from the `ASSIGNED` state.
4. **Resolution**: A ticket can be transitioned to `RESOLVED` only from the `IN_PROGRESS` state. Direct transition from `OPEN` or `ASSIGNED` is blocked.
5. **Closure**: Transitioning to `CLOSED` is allowed only from the `RESOLVED` state. Direct transition from `OPEN`, `ASSIGNED`, or `IN_PROGRESS` is blocked.
6. **No Reopening**: Once a ticket is `CLOSED`, it cannot transition to any other status. Attempting to reopen or modify a closed ticket throws an `InvalidTransitionException`.

### Summary of Valid and Invalid Transitions:
* **Valid Transitions**:
  * `OPEN` -> `ASSIGNED`
  * `ASSIGNED` -> `IN_PROGRESS`
  * `ASSIGNED` -> `ASSIGNED` (reassignment of agent)
  * `IN_PROGRESS` -> `RESOLVED`
  * `RESOLVED` -> `CLOSED`
* **Invalid Transitions (Blocked & Rejected)**:
  * `OPEN` -> `CLOSED`
  * `OPEN` -> `RESOLVED`
  * `ASSIGNED` -> `RESOLVED`
  * `ASSIGNED` -> `CLOSED`
  * `IN_PROGRESS` -> `CLOSED`
  * `CLOSED` -> `OPEN` / `ASSIGNED` / `IN_PROGRESS` / `RESOLVED` (Reopening is blocked)

---

## 5. REST API Documentation

### 1. File a New Ticket
* **Endpoint**: `POST /api/tickets`
* **Request Body**:
```json
{
  "customerId": 1,
  "title": "Cannot access dashboard",
  "description": "Getting a 403 error on settings.",
  "priority": "HIGH"
}
```
* **Response (201 Created)**: Returns the saved ticket object (status: `OPEN`, agent: `null`).

### 2. List All Tickets
* **Endpoint**: `GET /api/tickets`
* **Response (200 OK)**: Returns an array of all tickets in the database.

### 3. Search and Filter Tickets
* **Endpoint**: `GET /api/tickets/search`
* **Query Parameters**: `status` (optional), `priority` (optional), `agentId` (optional), `query` (optional - matches text in title or description)
* **Response (200 OK)**: Returns a filtered array of ticket objects.

### 4. Assign Agent
* **Endpoint**: `PUT /api/tickets/{id}/assign?agentId=10`
* **Response (200 OK)**: Returns the updated ticket object (status: `ASSIGNED`, agent set to Priya Reddy).

### 5. Transition Status
* **Endpoint**: `PUT /api/tickets/{id}/status?status=IN_PROGRESS`
* **Response (200 OK)**: Returns the updated ticket object with status set to `IN_PROGRESS`.

### 6. Resolve Ticket
* **Endpoint**: `PUT /api/tickets/{id}/resolve`
* **Response (200 OK)**: Returns the updated ticket object with status set to `RESOLVED`.

### 7. Close Ticket
* **Endpoint**: `PUT /api/tickets/{id}/close`
* **Response (200 OK)**: Returns the updated ticket object with status set to `CLOSED`.

### 8. Fetch Dashboard Metrics
* **Endpoint**: `GET /api/tickets/dashboard`
* **Response (200 OK)**:
```json
{
  "total": 5,
  "open": 1,
  "assigned": 1,
  "inProgress": 1,
  "resolved": 1,
  "closed": 1
}
```

---

## 6. SQL Tasks & Query Explanations

The assignment required writing five specific queries. These queries are detailed below and stored inside [database_scripts.sql](file:///c:/Users/GayathriAyyaluri/OneDrive%20-%20Agivant%20Technlogies%20India%20Pvt.%20Ltd/Desktop/Oreo%20Assignment/database_scripts.sql):

### A. Tickets by Priority
```sql
SELECT id, title, priority, status 
FROM ticket 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC;
```
* **Explanation**: Because priority is stored as text (enum value), ordering alphabetically (CRITICAL -> HIGH -> LOW -> MEDIUM) would fail. Using a `CASE` statement assigns a numeric weight to each priority level, ensuring critical tickets are correctly ordered first.

### B. Tickets by Agent
```sql
SELECT a.name AS agent_name, t.id AS ticket_id, t.title, t.status 
FROM ticket t
LEFT JOIN agent a ON t.agent_id = a.id
ORDER BY a.name NULLS FIRST;
```
* **Explanation**: Uses a `LEFT JOIN` to combine the `ticket` and `agent` tables. Using `LEFT JOIN` ensures tickets that do not yet have an assigned agent are still returned (with their agent name as `NULL`).

### C. Open Tickets
```sql
SELECT * FROM ticket 
WHERE status = 'OPEN';
```
* **Explanation**: A straightforward filter query displaying only records that have not yet had work begun or been assigned.

### D. Average Tickets per Agent
```sql
SELECT ROUND(AVG(ticket_count), 2) AS average_tickets_per_agent
FROM (
    SELECT a.id, COUNT(t.id) AS ticket_count
    FROM agent a
    LEFT JOIN ticket t ON a.id = t.agent_id
    GROUP BY a.id
) AS agent_ticket_counts;
```
* **Explanation**: Calculating this average accurately requires counting tickets for **every** agent first. A subquery groups tickets by agent using a `LEFT JOIN` (so agents with 0 assigned tickets are included as `0` instead of skipped). The outer query then takes the mathematical `AVG` of those counts.

### E. Highest-Priority Unresolved Tickets
```sql
SELECT id, title, priority, status, agent_id 
FROM ticket 
WHERE status NOT IN ('RESOLVED', 'CLOSED') 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC, created_at ASC;
```
* **Explanation**: Unresolved tickets are active tickets (`OPEN`, `ASSIGNED`, or `IN_PROGRESS`). We exclude resolved and closed tickets, and then sort by priority weight. We add a secondary sort by `created_at ASC` so that older unresolved issues are shown first (FIFO queue).

---

## 6. Testing Strategy & Automated Test Cases

The application uses **JUnit 5** and **Mockito** for its automated business logic verification. The complete suite consists of **16 comprehensive test cases** that validate both positive business paths and negative edge cases.

### Test execution command:
```powershell
$env:JAVA_HOME = ".\.tools\jdk-17"; $env:Path = ".\.tools\jdk-17\bin;.\.tools\maven\bin;" + $env:Path; mvn test
```

### Automated Test Cases List:
1. **`shouldCreateTicketSuccessfully`**
   * *Type*: Positive Scenario
   * *Verifies*: Creating a ticket with valid fields saves the entity in H2, generates an ID, sets initial status to `OPEN`, and stores the correct customer relationship.
2. **`shouldFailToCreateTicketWhenMandatoryFieldIsMissing`**
   * *Type*: Negative Scenario
   * *Verifies*: Passing a request without a customer ID or empty fields throws `IllegalArgumentException` in the service layer, keeping the database unchanged.
3. **`shouldAssignTicketToValidAgentSuccessfully`**
   * *Type*: Positive Scenario
   * *Verifies*: Assigning a ticket to a valid agent successfully transitions the status from `OPEN` to `ASSIGNED` and links the agent.
4. **`shouldRejectAssignmentToNonexistentAgent`**
   * *Type*: Negative Scenario
   * *Verifies*: Attempting to assign an agent with a nonexistent ID (e.g. `99999`) throws `IllegalArgumentException`, leaves the ticket's state unchanged, and prevents invalid relations.
5. **`shouldAllowOpenToAssignedTransition`**
   * *Type*: Valid Transition
   * *Verifies*: Successful status shift from `OPEN` to `ASSIGNED`.
6. **`shouldAllowAssignedToInProgressTransition`**
   * *Type*: Valid Transition
   * *Verifies*: Successful status shift from `ASSIGNED` to `IN_PROGRESS`.
7. **`shouldAllowInProgressToResolvedTransition`**
   * *Type*: Valid Transition
   * *Verifies*: Successful status shift from `IN_PROGRESS` to `RESOLVED`.
8. **`shouldAllowResolvedToClosedTransition`**
   * *Type*: Valid Transition
   * *Verifies*: Successful status shift from `RESOLVED` to `CLOSED`.
9. **`shouldRejectOpenToClosedTransition`**
   * *Type*: Invalid Transition (Negative)
   * *Verifies*: Direct closure of open tickets is rejected, status remains `OPEN`, and no changes are saved.
10. **`shouldRejectOpenToResolvedTransition`**
   * *Type*: Invalid Transition (Negative)
   * *Verifies*: Direct resolution of open tickets is rejected, status remains `OPEN`, and no changes are saved.
11. **`shouldRejectAssignedToResolvedTransition`**
    * *Type*: Invalid Transition (Negative)
    * *Verifies*: Directly resolving an assigned ticket without starting work is rejected, status remains `ASSIGNED`.
12. **`shouldRejectInProgressToClosedTransition`**
    * *Type*: Invalid Transition (Negative)
    * *Verifies*: Directly closing an in-progress ticket is rejected, status remains `IN_PROGRESS`.
13. **`shouldRejectClosedToOpenTransition`**
    * *Type*: Locked State (Negative)
    * *Verifies*: Reopening a closed ticket back to `OPEN` is blocked; status remains `CLOSED`.
14. **`shouldRejectClosedToAssignedTransition`**
    * *Type*: Locked State (Negative)
    * *Verifies*: Assigning/reopening a closed ticket to `ASSIGNED` is blocked; status remains `CLOSED`.
15. **`shouldRejectClosedToInProgressTransition`**
    * *Type*: Locked State (Negative)
    * *Verifies*: Transitioning a closed ticket to `IN_PROGRESS` is blocked; status remains `CLOSED`.
16. **`shouldRejectClosedToResolvedTransition`**
    * *Type*: Locked State (Negative)
    * *Verifies*: Transitioning a closed ticket to `RESOLVED` is blocked; status remains `CLOSED`.

---

## 7. Interview Preparation Guide (Manager Q&A)

Here is a list of questions your manager or technical interviewer is highly likely to ask, along with how you should explain the answers to demonstrate deep, professional ownership of the code:

### Q1: Why did you separate logic into Controller, Service, and Repository layers?
* **Your Answer**: *"This is the **Separation of Concerns** principle. Controllers should only be responsible for HTTP request handling (receiving HTTP parameters and validating request bodies). Repositories should only deal with database queries (SQL/JPA transactions). The **Service Layer** is where the actual business rules reside (like status workflow validations). By isolating the business rules in the Service layer, we can easily test them in isolation using unit tests, and if we change our database schema or REST framework, our business logic remains untouched."*

### Q2: What is the purpose of the `setup_java.ps1` and `run.ps1` scripts?
* **Your Answer**: *"I wanted to make the project **completely self-contained and zero-setup**. Instead of assuming the developer already has Java 17 and Maven installed globally and properly configured in their environment variables, these scripts download a portable version of OpenJDK 17 and Maven locally inside the project. They temporarily set the environment paths and run the Maven wrapper command. This guarantees that anyone can build, test, and run the project locally simply by executing `./run.ps1`."*

### Q3: How are invalid status transitions handled in the code?
* **Your Answer**: *"I created a custom runtime exception named `InvalidTransitionException`. Inside `TicketService`, before any status change occurs, the code calls `validateTransition(currentStatus, targetStatus)`. If the request violates our business rules—such as trying to reopen a closed ticket or bypassing the assignment phase—the method throws this custom exception. This immediately rolls back the database transaction."*

### Q4: How does the application convert these custom Java exceptions into REST API error responses?
* **Your Answer**: *"I implemented a global exception handler using Spring Boot's `@ControllerAdvice` pattern. The class `GlobalExceptionHandler` intercepts exceptions like `InvalidTransitionException` or data validation failures globally. It handles them and returns a clean, structured JSON object containing a HTTP `400 Bad Request` status and the exact error description. This keeps our controllers clean and ensures the JavaScript frontend can always display the correct error alert to the user."*

### Q5: How did you implement validation on incoming data when creating a ticket?
* **Your Answer**: *"I used **Jakarta Bean Validation** annotations inside the `TicketRequest` DTO. Fields like `title` and `description` are marked with `@NotBlank` and `@Size(max = ...)` annotations, and `customerId` is marked with `@NotNull`. In the `TicketController`, the parameter is annotated with `@Valid`. When a request arrives, Spring automatically validates these fields. If any field fails validation, a `MethodArgumentNotValidException` is thrown, which our global exception handler catches to send a friendly error payload back to the client."*

### Q6: How does the frontend fetch counts for the dashboard cards?
* **Your Answer**: *"The frontend JavaScript makes an asynchronous `fetch` request to `GET /api/tickets/dashboard`. The backend service queries the counts for each individual status (`OPEN`, `ASSIGNED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`) using Spring Data JPA's count-by-status query methods. It aggregates these counts into a single lightweight DTO (`DashboardStats`), which is returned to the client. This is far more efficient than fetching all tickets and counting them in JavaScript."*

### Q7: Why did you use H2 database, and how can we switch to PostgreSQL/MySQL in production?
* **Your Answer**: *"I used H2 as an **in-memory database** for local development and demonstration. It requires zero configuration, runs instantly in RAM, and boots up seed data using `schema.sql` and `data.sql` automatically. To switch to a production database like MySQL or PostgreSQL, we only need to change the database connection details (JDBC URL, username, password, and driver class) inside the `application.properties` configuration file. The JPA entities and database queries will automatically adapt because Hibernate translates the JPQL to the target database dialect."*

### Q8: How did you calculate the average tickets per agent in SQL?
* **Your Answer**: *"To calculate the average accurately, we cannot simply divide total tickets by total agents, because we must account for agents who currently have 0 tickets assigned. I wrote a nested query. The **inner subquery** groups tickets by agent using a `LEFT JOIN` and a `COUNT(t.id)` so agents with no tickets are counted as `0`. The **outer query** then performs a mathematical `AVG` function on those counts to return the true statistical average."*

### Q9: How do your JUnit tests verify the workflow transitions?
* **Your Answer**: *"I wrote JUnit 5 unit tests for `TicketService` using **Mockito** to mock the repository layer. The tests mock database responses and verify:
  * That creating a ticket sets the initial status to `OPEN`.
  * That assigning a valid agent transitions the status to `ASSIGNED`.
  * That invalid transitions (like reopening a closed ticket) correctly throw `InvalidTransitionException`.
  This allows us to verify all business rules in milliseconds without booting up the entire web server or touching a physical database."*

### Q10: How does the frontend JavaScript know which agents are available for assignment?
* **Your Answer**: *"The frontend is completely dynamic and does not hardcode any IDs. When the page loads, the JavaScript queries `GET /api/agents`. It reads the list of agents from the database and inserts them as options into the assignment selection dropdown. This ensures that if we add new support agents to the database, they immediately appear in the UI without modifying a single line of frontend code."*
