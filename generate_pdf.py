import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Preformatted
from reportlab.pdfgen import canvas

# Define custom canvas to handle headers, footers, and page numbers dynamically
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return  # skip cover page
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor('#0B3C5D'))
        
        # Draw header
        self.drawString(54, 750, "CUSTOMER SUPPORT TICKET SYSTEM")
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor('#5B6570'))
        self.drawRightString(558, 750, "TECHNICAL & FUNCTIONAL DOCUMENTATION")
        
        self.setStrokeColor(colors.HexColor('#D3D3D3'))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)
        
        # Draw footer
        self.line(54, 55, 558, 55)
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 42, page_text)
        self.drawString(54, 42, "Confidential - For Internal Use Only")
        self.restoreState()

def build_pdf():
    pdf_path = "Customer-Support-Ticket-System-Documentation.pdf"
    
    # 54pt margin = 0.75 in. Printable width = 612 - 108 = 504 pt. Printable height = 792 - 108 = 684 pt.
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Define custom styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=colors.HexColor('#0B3C5D'),
        alignment=TA_CENTER,
        spaceAfter=15
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#1D2731'),
        alignment=TA_CENTER,
        spaceAfter=30
    )
    tech_style = ParagraphStyle(
        'CoverTech',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor('#5B6570'),
        alignment=TA_CENTER,
        spaceAfter=180
    )
    meta_style = ParagraphStyle(
        'CoverMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#323232'),
        alignment=TA_CENTER
    )
    h1_style = ParagraphStyle(
        'H1Custom',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#0B3C5D'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'H2Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#1D2731'),
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#323232'),
        spaceAfter=8
    )
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#323232'),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    code_style = ParagraphStyle(
        'CodeCustom',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor('#111111'),
        backColor=colors.HexColor('#F4F4F4'),
        borderColor=colors.HexColor('#D3D3D3'),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=4,
        spaceAfter=8
    )
    
    # Helper to generate tables
    def make_table(data, col_widths, align='LEFT'):
        processed_data = []
        h_style = ParagraphStyle('THStyle', fontName='Helvetica-Bold', fontSize=9, leading=11, textColor=colors.white)
        c_style = ParagraphStyle('TDStyle', fontName='Helvetica', fontSize=8, leading=10.5, textColor=colors.HexColor('#323232'))
        for r_idx, row in enumerate(data):
            processed_row = []
            for col in row:
                if isinstance(col, str):
                    style = h_style if r_idx == 0 else c_style
                    processed_row.append(Paragraph(col, style))
                else:
                    processed_row.append(col)
            processed_data.append(processed_row)
            
        t = Table(processed_data, colWidths=col_widths, hAlign=align)
        t_style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0B3C5D')),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D3D3D3')),
        ])
        for i in range(1, len(data)):
            bg_color = colors.HexColor('#F9F9F9') if i % 2 == 1 else colors.white
            t_style.add('BACKGROUND', (0,i), (-1,i), bg_color)
        t.setStyle(t_style)
        return t

    story = []

    # ==========================================
    # PAGE 1: COVER PAGE
    # ==========================================
    story.append(Spacer(1, 100))
    story.append(Paragraph("Customer Support Ticket System", title_style))
    story.append(Paragraph("Technical & Functional Documentation", subtitle_style))
    story.append(Paragraph("Spring Boot • Spring Data JPA • H2 Database • Java 17 • Vanilla HTML/CSS/JavaScript", tech_style))
    story.append(Paragraph("<b>Version:</b> 1.0.0<br/><b>Date:</b> August 2026<br/><b>Author:</b> Lead Systems Engineer<br/><b>Repository:</b> Gayathri971/Customer-Support-Ticket-System", meta_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 2: TABLE OF CONTENTS
    # ==========================================
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(Spacer(1, 10))
    
    toc_data = [
        ["Section", "Description", "Page"],
        ["1. Project Overview", "System goals, targets, lifecycle details, and core objectives.", "3"],
        ["2. Technology Stack", "Layers, selected technologies, and concrete business reasons.", "3"],
        ["3. Application Architecture", "Layer structures, packages, and end-to-end execution flows.", "4"],
        ["4. Data Model", "Entity Relationship summaries, table definitions, and constraints.", "5"],
        ["5. Business Rules", "Strict transition state machine, reopen blocks, and validation rules.", "6"],
        ["6. REST API Reference", "Path endpoints, payloads, parameter details, and JSON examples.", "7"],
        ["7. SQL Reporting Queries", "Standalone analytical queries from database_scripts.sql.", "9"],
        ["8. Frontend", "HTML structure, CSS grid layout, and asynchronous Fetch UI logic.", "10"],
        ["9. Testing", "Automated unit test strategy, mock data, and 16 JUnit 5 test cases.", "11"],
        ["10. Setup & Run Instructions", "JDK, database configuration settings, and script executables.", "13"],
        ["11. Application Screenshots", "Dashboard, registry views, creation forms, and status guides.", "14"],
        ["12. Future Enhancements", "Authentication, SLA thresholds, email logs, and audit trails.", "15"]
    ]
    story.append(make_table(toc_data, [130, 320, 54]))
    story.append(PageBreak())

    # ==========================================
    # PAGE 3: OVERVIEW & TECH STACK
    # ==========================================
    story.append(Paragraph("1. Project Overview", h1_style))
    story.append(Paragraph(
        "The Customer Support Ticket System is a production-ready, full-stack application designed to organize and streamline support operations. It serves as a centralized help desk repository where customers file issues and agents track work to completion. The system enforces strict architectural layers and dynamic business-rule validation, guaranteeing that operations remain consistent and audit trails are preserved.",
        body_style
    ))
    story.append(Paragraph("1.1 Objectives", h2_style))
    story.append(Paragraph("• Centralize help desk interactions into a secure, structured database registry.", bullet_style))
    story.append(Paragraph("• Enforce a strict sequential status pipeline to ensure systematic issue resolution.", bullet_style))
    story.append(Paragraph("• Provide real-time operational metrics and load distribution statistics on a clean UI dashboard.", bullet_style))
    story.append(Paragraph("• Verify relationships dynamically to prevent assignments to nonexistent staff or invalid customers.", bullet_style))
    story.append(Paragraph("• Deliver a zero-setup local deployment model using self-contained JDK/Maven run scripts.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("2. Technology Stack", h1_style))
    tech_data = [
        ["Layer", "Technology", "Purpose"],
        ["Language", "Java 17", "Standardized application compile environment with modern OOP capabilities."],
        ["Framework", "Spring Boot 3.2.5", "Dependency injection, auto-configuration web server, and transaction management."],
        ["Persistence", "Spring Data JPA / Hibernate", "Object-Relational Mapping (ORM) and abstraction over raw database queries."],
        ["Database", "H2 In-Memory Database", "Fast, self-initializing SQL engine that runs in RAM for local development."],
        ["Validation", "Jakarta Bean Validation", "Declarative constraint validation (e.g. @NotBlank) on incoming request payloads."],
        ["Build Tool", "Apache Maven", "Dependency lifecycle management and standard project compiler."],
        ["Frontend", "HTML5 / CSS3 / JavaScript", "Responsive, glassmorphic customer dashboard making asynchronous Fetch API calls."],
        ["Testing", "JUnit 5 / Mockito", "Automated unit test suite validating business logic mock states in isolation."]
    ]
    story.append(make_table(tech_data, [90, 130, 284]))
    story.append(PageBreak())

    # ==========================================
    # PAGE 4: APPLICATION ARCHITECTURE
    # ==========================================
    story.append(Paragraph("3. Application Architecture", h1_style))
    story.append(Paragraph(
        "The backend is structured as a classical Layered Architecture, enforcing separation of concerns between web handling, service transactions, and persistence operations. This ensures decoupling and easier testability:",
        body_style
    ))
    story.append(Paragraph("• <b>Controller Layer</b>: Exposes HTTP REST endpoints, validates request payloads, and translates exceptions into structured JSON responses.", bullet_style))
    story.append(Paragraph("• <b>Service Layer</b>: Enforces the strict transition state machine, verifies database reference integrity, and manages database transactions.", bullet_style))
    story.append(Paragraph("• <b>Repository Layer</b>: Inherits Spring Data JPA interfaces to provide basic CRUD operations and custom JPQL filters.", bullet_style))
    story.append(Paragraph("• <b>Entity/Data Layer</b>: Maps direct SQL relationships using standard JPA annotation tables.", bullet_style))

    story.append(Paragraph("3.1 Package Structure", h2_style))
    package_text = """com.support.ticket
├── TicketSystemApplication.java (Main Application Bootstrapper)
├── controller/                  (HTTP REST Endpoints)
│   ├── AgentController.java
│   ├── CustomerController.java
│   └── TicketController.java
├── dto/                         (Request/Response DTO Payloads)
│   ├── DashboardStats.java
│   └── TicketRequest.java
├── exception/                   (Custom Exception Handler Advisors)
│   ├── GlobalExceptionHandler.java
│   └── InvalidTransitionException.java
├── model/                       (JPA Database Models & Enums)
│   ├── Agent.java
│   ├── Customer.java
│   ├── Ticket.java
│   ├── TicketPriority.java      (Enum: LOW, MEDIUM, HIGH, CRITICAL)
│   └── TicketStatus.java        (Enum: OPEN, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED)
├── repository/                  (JPA Repository Interfaces)
│   ├── AgentRepository.java
│   ├── CustomerRepository.java
│   └── TicketRepository.java
└── service/                     (Business Logic Services)
    └── TicketService.java"""
    story.append(Paragraph(package_text.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("3.2 Application Flow", h2_style))
    story.append(Paragraph(
        "<b>Request Pipeline</b>: Frontend Action &rarr; HTTP PUT Request &rarr; Controller Interceptor &rarr; Service State Validation &rarr; JPA Repository Transaction &rarr; Database Write &rarr; Success Callback DOM Update.",
        body_style
    ))
    story.append(PageBreak())

    # ==========================================
    # PAGE 5: DATA MODEL
    # ==========================================
    story.append(Paragraph("4. Data Model", h1_style))
    story.append(Paragraph(
        "The relational database schema is managed in memory by H2 and initialized using DDL scripts. The schema consists of three primary tables: customers, agents, and tickets. Foreign keys tie tickets to customer requesters and assigned agent staff.",
        body_style
    ))
    
    story.append(Paragraph("4.1 Customer Table (customer)", h2_style))
    cust_data = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Unique identifier for the customer."],
        ["name", "VARCHAR(100)", "NOT NULL", "Full name of the customer."],
        ["email", "VARCHAR(100)", "NOT NULL, UNIQUE", "Unique email address for communication."]
    ]
    story.append(make_table(cust_data, [60, 100, 150, 194]))

    story.append(Paragraph("4.2 Agent Table (agent)", h2_style))
    agent_data = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Unique identifier for the agent."],
        ["name", "VARCHAR(100)", "NOT NULL", "Full name of the support agent."],
        ["email", "VARCHAR(100)", "NOT NULL, UNIQUE", "Support email address for tasks."]
    ]
    story.append(make_table(agent_data, [60, 100, 150, 194]))

    story.append(Paragraph("4.3 Ticket Table (ticket)", h2_style))
    tkt_data = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Unique identifier starting at 101."],
        ["title", "VARCHAR(150)", "NOT NULL", "Brief summary of the support request."],
        ["description", "VARCHAR(2000)", "NOT NULL", "Elaborate reproduction steps / logs."],
        ["status", "VARCHAR(50)", "NOT NULL", "State enum: OPEN, ASSIGNED, etc."],
        ["priority", "VARCHAR(50)", "NOT NULL", "Severity enum: LOW, MEDIUM, etc."],
        ["customer_id", "BIGINT", "NOT NULL, FK -> customer(id)", "Links the ticket requester."],
        ["agent_id", "BIGINT", "NULL, FK -> agent(id)", "Links the assigned support staff."],
        ["created_at", "TIMESTAMP", "NOT NULL, DEFAULT NOW", "Record insertion timestamp."],
        ["updated_at", "TIMESTAMP", "NOT NULL, DEFAULT NOW", "Last record modification timestamp."]
    ]
    story.append(make_table(tkt_data, [70, 90, 160, 184]))
    
    story.append(Paragraph("4.4 Relationships", h2_style))
    story.append(Paragraph("• <b>Customer (1) to Ticket (Many)</b>: A customer can file multiple support tickets; a ticket is requested by exactly one customer (ON DELETE CASCADE).", bullet_style))
    story.append(Paragraph("• <b>Agent (1) to Ticket (Many)</b>: An agent can be assigned to multiple tickets; a ticket is assigned to at most one agent (ON DELETE SET NULL).", bullet_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 6: BUSINESS RULES
    # ==========================================
    story.append(Paragraph("5. Business Rules", h1_style))
    story.append(Paragraph(
        "All business logic constraints are strictly enforced in the Service Layer inside `TicketService.java` rather than only in the UI client, ensuring full API security.",
        body_style
    ))
    
    story.append(Paragraph("5.1 Valid Ticket Status Workflow", h2_style))
    story.append(Paragraph("The ticket status lifecycle must strictly follow a single-successor linear pipeline:", body_style))
    story.append(Paragraph("<b>[ OPEN ] &rarr; [ ASSIGNED ] &rarr; [ IN_PROGRESS ] &rarr; [ RESOLVED ] &rarr; [ CLOSED ]</b>", ParagraphStyle('CenterBold', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#0B3C5D'), alignment=TA_CENTER, spaceAfter=8)))
    story.append(Paragraph("• <b>OPEN &rarr; ASSIGNED</b>: Transition succeeds only when an agent is successfully assigned. An unassigned ticket must remain OPEN.", bullet_style))
    story.append(Paragraph("• <b>ASSIGNED &rarr; IN_PROGRESS</b>: Succeeded when work starts. Transitioning directly from OPEN is blocked.", bullet_style))
    story.append(Paragraph("• <b>IN_PROGRESS &rarr; RESOLVED</b>: Succeeded when work is completed. Direct transition from ASSIGNED is blocked.", bullet_style))
    story.append(Paragraph("• <b>RESOLVED &rarr; CLOSED</b>: Succeeded when the customer/system closes the log. Direct transitions from active stages (OPEN, ASSIGNED, IN_PROGRESS) are blocked.", bullet_style))

    story.append(Paragraph("5.2 Closed Tickets Cannot Be Reopened", h2_style))
    story.append(Paragraph("Once a ticket status reaches <b>CLOSED</b>, it is locked. The system blocks any operations attempting to transition a CLOSED ticket back to OPEN, ASSIGNED, IN_PROGRESS, or RESOLVED. Any attempts raise an `InvalidTransitionException`.", body_style))

    story.append(Paragraph("5.3 Valid Agent Assignment", h2_style))
    story.append(Paragraph("Every agent assignment must reference a valid, existing agent ID in the database. If a nonexistent agent ID (such as `99999`) is passed directly to the API, the system rejects the transaction with an `IllegalArgumentException` and the database remains unmodified.", body_style))

    story.append(Paragraph("5.4 Mandatory Field Validations", h2_style))
    story.append(Paragraph("The service layer verifies that `customerId`, `title`, `description`, and `priority` are supplied during creation. Empty, blank, or null inputs are rejected instantly before database insertion.", body_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 7: REST API REFERENCE
    # ==========================================
    story.append(Paragraph("6. REST API Reference", h1_style))
    story.append(Paragraph("All API endpoints return JSON payloads and enforce standard HTTP status codes.", body_style))
    
    story.append(Paragraph("6.1 Ticket Registry Endpoints", h2_style))
    endpoints_data = [
        ["Method", "Endpoint", "Description"],
        ["GET", "/api/tickets", "List all tickets stored in the database."],
        ["GET", "/api/tickets/search", "Query tickets filtered by status, priority, agentId, and query text."],
        ["GET", "/api/tickets/dashboard", "Fetch aggregated stats counters for the dashboard cards."],
        ["POST", "/api/tickets", "Initialize a new ticket in the OPEN state."],
        ["PUT", "/api/tickets/{id}/assign?agentId={id}", "Assign / reassign an agent to a ticket (Transitions OPEN to ASSIGNED)."],
        ["PUT", "/api/tickets/{id}/status?status={status}", "Transition a ticket status (e.g. ASSIGNED to IN_PROGRESS)."],
        ["PUT", "/api/tickets/{id}/resolve", "Transition a ticket from IN_PROGRESS to RESOLVED."],
        ["PUT", "/api/tickets/{id}/close", "Transition a ticket from RESOLVED to CLOSED (locked)."]
    ]
    story.append(make_table(endpoints_data, [60, 240, 204]))

    story.append(Paragraph("6.2 Customer & Agent Endpoints", h2_style))
    other_endpoints = [
        ["Method", "Endpoint", "Description"],
        ["GET", "/api/customers", "List all Customers registered in the system (used for creation dropdowns)."],
        ["GET", "/api/agents", "List all Support Agents registered in the system (used for assignment dropdowns)."]
    ]
    story.append(make_table(other_endpoints, [60, 240, 204]))
    story.append(PageBreak())

    # ==========================================
    # PAGE 8: SAMPLE REST REQUESTS
    # ==========================================
    story.append(Paragraph("6.3 Sample Request — Create Ticket", h2_style))
    story.append(Paragraph("<b>POST /api/tickets</b><br/>Content-Type: application/json", body_style))
    create_json = """{
  "customerId": 1,
  "title": "Laptop Wi-Fi Issue",
  "description": "Unable to connect the laptop to the office Wi-Fi.",
  "priority": "HIGH"
}"""
    story.append(Paragraph(create_json.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("6.4 Sample Request — Assign Agent", h2_style))
    story.append(Paragraph("<b>PUT /api/tickets/101/assign?agentId=1</b>", body_style))
    assign_resp = """{
  "id": 101,
  "title": "Laptop Wi-Fi Issue",
  "status": "ASSIGNED",
  "priority": "HIGH",
  "customer": { "id": 1, "name": "Rahul Sharma", "email": "rahul.sharma@example.com" },
  "agent": { "id": 1, "name": "Priya Reddy", "email": "priya.reddy@support.com" }
}"""
    story.append(Paragraph(assign_resp.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("6.5 Sample Request — Update Status (Start Work)", h2_style))
    story.append(Paragraph("<b>PUT /api/tickets/101/status?status=IN_PROGRESS</b>", body_style))

    story.append(Paragraph("6.6 Sample Error Response — Reopening Closed Ticket", h2_style))
    story.append(Paragraph("<b>PUT /api/tickets/107/status?status=OPEN</b><br/>Response: 400 Bad Request", body_style))
    error_resp = """{
  "error": "Operation not allowed: A CLOSED ticket cannot be reopened or modified.",
  "status": 400,
  "timestamp": "2026-08-24T16:30:15"
}"""
    story.append(Paragraph(error_resp.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 9: SQL REPORTING QUERIES
    # ==========================================
    story.append(Paragraph("7. SQL Reporting Queries", h1_style))
    story.append(Paragraph(
        "A set of standalone analytical SQL reporting queries are implemented and stored inside `database_scripts.sql` to demonstrate key relational commands:",
        body_style
    ))
    
    story.append(Paragraph("A. Tickets by Priority Weighting", h2_style))
    q_a = """SELECT id, title, priority, status FROM ticket 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC;"""
    story.append(Paragraph(q_a.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("B. Tickets Assigned to Support Staff", h2_style))
    q_b = """SELECT a.name AS agent_name, t.id AS ticket_id, t.title, t.status 
FROM ticket t
LEFT JOIN agent a ON t.agent_id = a.id
ORDER BY a.name NULLS FIRST;"""
    story.append(Paragraph(q_b.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("D. Average Tickets per Support Agent", h2_style))
    q_d = """SELECT ROUND(AVG(ticket_count), 2) AS average_tickets_per_agent
FROM (
    SELECT a.id, COUNT(t.id) AS ticket_count
    FROM agent a
    LEFT JOIN ticket t ON a.id = t.agent_id
    GROUP BY a.id
) AS agent_ticket_counts;"""
    story.append(Paragraph(q_d.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("E. Highest-Priority Unresolved Tickets (FIFO Queue)", h2_style))
    q_e = """SELECT id, title, priority, status, agent_id FROM ticket 
WHERE status NOT IN ('RESOLVED', 'CLOSED') 
ORDER BY CASE priority 
    WHEN 'CRITICAL' THEN 1 
    WHEN 'HIGH' THEN 2 
    WHEN 'MEDIUM' THEN 3 
    WHEN 'LOW' THEN 4 
    ELSE 5 
END ASC, created_at ASC;"""
    story.append(Paragraph(q_e.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 10: FRONTEND
    # ==========================================
    story.append(Paragraph("8. Frontend UI Integration", h1_style))
    story.append(Paragraph(
        "The frontend is implemented as a modern single-page-application (SPA) landing portal. It does not use heavy JS frameworks, keeping code lightweight and easy to review.",
        body_style
    ))
    story.append(Paragraph("• <b>index.html</b>: Defines the semantic layouts, split panels (left menu navigation sidebar, right main views), statistics cards, horizontal bar chart placeholders, and forms modal dialog containers.", bullet_style))
    story.append(Paragraph("• <b>style.css</b>: Implements modern dark themes, custom CSS variables, glassmorphic filters card blocks, status badge color fills, and keyframe slide-in notification toasts.", bullet_style))
    story.append(Paragraph("• <b>app.js</b>: Handles tab routing, triggers API endpoints dynamically via Fetch API, performs mathematical percentage formulas to adjust the progress bar track fills, and inserts dynamic HTML nodes into the DOM.", bullet_style))

    story.append(Paragraph("8.1 Dynamic Chart Progress Calculation", h2_style))
    story.append(Paragraph("To ensure the horizontal bar chart accurately reflects database loads without throwing division-by-zero errors when no tickets match, the JS calculates status load weights using defensive boundaries:", body_style))
    js_code = """const total = stats.total;
if (total > 0) {
    updateProgressBar('open', (stats.open / total) * 100);
    updateProgressBar('assigned', (stats.assigned / total) * 100);
    updateProgressBar('in-progress', (stats.inProgress / total) * 100);
    updateProgressBar('resolved', (stats.resolved / total) * 100);
    updateProgressBar('closed', (stats.closed / total) * 100);
}"""
    story.append(Paragraph(js_code.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("8.2 Search and Drill-down Click Filters", h2_style))
    story.append(Paragraph("Users can click on any status bar in the dashboard. The JS intercepts this action, switches the view-panel tab to the registry table, automatically applies a status filter, and queries the database search endpoint dynamically.", body_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 11: TESTING STRATEGY
    # ==========================================
    story.append(Paragraph("9. Testing", h1_style))
    story.append(Paragraph(
        "The application has an automated test suite inside `TicketServiceTest.java` implemented with JUnit 5. It contains 16 comprehensive test cases validating all business rules, positive flows, and negative exceptions under isolated mock states.",
        body_style
    ))
    
    story.append(Paragraph("9.1 Verification Scenarios Matrix", h2_style))
    
    test_cases_data = [
        ["Test Case", "Scenario Description", "Input ID", "Expected Assertion Status"],
        ["shouldCreateTicketSuccessfully", "Filing valid ticket with non-empty fields.", "Cust: 1", "Saves ticket; Status: OPEN."],
        ["shouldFailToCreateTicketWhenMandatoryFieldIsMissing", "Filing request with null Customer ID.", "Cust: null", "Throws IllegalArgumentException."],
        ["shouldAssignTicketToValidAgentSuccessfully", "Assigning ticket to an existing agent.", "Agent: 10", "Saves; Status: ASSIGNED."],
        ["shouldRejectAssignmentToNonexistentAgent", "Assigning ticket to agent ID 99999.", "Agent: 99999", "Throws IllegalArgumentException; State stays OPEN."],
        ["shouldAllowOpenToAssignedTransition", "Valid workflow shift via assign API.", "Agent: 10", "Succeeds; Status: ASSIGNED."],
        ["shouldAllowAssignedToInProgressTransition", "Valid status shift to start work.", "Status: IN_PROGRESS", "Succeeds; Status: IN_PROGRESS."],
        ["shouldAllowInProgressToResolvedTransition", "Valid status shift to resolve.", "Status: RESOLVED", "Succeeds; Status: RESOLVED."],
        ["shouldAllowResolvedToClosedTransition", "Valid status shift to close.", "Status: CLOSED", "Succeeds; Status: CLOSED."],
        ["shouldRejectOpenToClosedTransition", "Invalid jump shortcut transition.", "Status: CLOSED", "Throws InvalidTransitionException; Stays OPEN."],
        ["shouldRejectOpenToResolvedTransition", "Invalid jump shortcut transition.", "Status: RESOLVED", "Throws InvalidTransitionException; Stays OPEN."]
    ]
    story.append(make_table(test_cases_data, [130, 170, 74, 130]))
    story.append(PageBreak())

    # ==========================================
    # PAGE 12: TESTING CONTINUED
    # ==========================================
    story.append(Paragraph("9.2 Verification Scenarios (Continued)", h2_style))
    test_cases_data_2 = [
        ["Test Case", "Scenario Description", "Input ID", "Expected Assertion Status"],
        ["shouldRejectAssignedToResolvedTransition", "Invalid jump (skipping IN_PROGRESS).", "Status: RESOLVED", "Throws InvalidTransitionException; Stays ASSIGNED."],
        ["shouldRejectInProgressToClosedTransition", "Invalid jump (skipping RESOLVED).", "Status: CLOSED", "Throws InvalidTransitionException; Stays IN_PROGRESS."],
        ["shouldRejectClosedToOpenTransition", "Reopening attempt on locked ticket.", "Status: OPEN", "Throws InvalidTransitionException; Stays CLOSED."],
        ["shouldRejectClosedToAssignedTransition", "Reassignment attempt on locked ticket.", "Status: ASSIGNED", "Throws InvalidTransitionException; Stays CLOSED."],
        ["shouldRejectClosedToInProgressTransition", "Progress attempt on locked ticket.", "Status: IN_PROGRESS", "Throws InvalidTransitionException; Stays CLOSED."],
        ["shouldRejectClosedToResolvedTransition", "Resolution attempt on locked ticket.", "Status: RESOLVED", "Throws InvalidTransitionException; Stays CLOSED."]
    ]
    story.append(make_table(test_cases_data_2, [135, 165, 74, 130]))

    story.append(Paragraph("9.3 Mock Data Setup", h2_style))
    story.append(Paragraph("The test framework does not rely on local SQL insertions. In `setUp()`, we mock the repository entities and generate clean target relationships:", body_style))
    setup_code = """@BeforeEach
void setUp() {
    mockCustomer = new Customer("Rahul Sharma", "rahul.sharma@example.com");
    mockCustomer.setId(1L);
    mockAgent = new Agent("Priya Reddy", "priya.reddy@support.com");
    mockAgent.setId(10L);
    mockTicket = new Ticket();
    mockTicket.setId(100L);
    mockTicket.setStatus(TicketStatus.OPEN);
}"""
    story.append(Paragraph(setup_code.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("9.4 Test Execution", h2_style))
    story.append(Paragraph("To execute the full test suite and verify that all 16 assertions pass, run the build command in the terminal:", body_style))
    story.append(Paragraph("$env:JAVA_HOME = \".\\.tools\\jdk-17\"; $env:Path = \".\\.tools\\jdk-17\\bin;.\\.tools\\maven\\bin;\" + $env:Path; mvn test", code_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 13: SETUP & RUNNING INSTRUCTIONS
    # ==========================================
    story.append(Paragraph("10. Setup & Running Instructions", h1_style))
    story.append(Paragraph("The project is designed with a zero-setup local deployment model, meaning all compilers and dependencies run in isolated project directories.", body_style))
    
    story.append(Paragraph("10.1 Prerequisites", h2_style))
    story.append(Paragraph("• <b>Operating System</b>: Windows, macOS, or Linux.", bullet_style))
    story.append(Paragraph("• <b>Environment Tools</b>: PowerShell 5.1+ (Windows) or Bash terminal (Unix).", bullet_style))
    story.append(Paragraph("• <b>Git Client</b>: Installed for repository management and version tracking.", bullet_style))

    story.append(Paragraph("10.2 Database & Configuration Properties", h2_style))
    story.append(Paragraph("The application runs on an in-memory SQL database. Configuration details reside in `src/main/resources/application.properties`:", body_style))
    prop_text = """server.port=8080
spring.datasource.url=jdbc:h2:mem:ticketdb
spring.datasource.driverClassName=org.h2.Driver
spring.datasource.username=sa
spring.datasource.password=
spring.jpa.database-platform=org.hibernate.dialect.H2Dialect
spring.h2.console.enabled=true
spring.h2.console.path=/h2-console
spring.sql.init.mode=always"""
    story.append(Paragraph(prop_text.replace(" ", "&nbsp;").replace("\n", "<br/>"), code_style))

    story.append(Paragraph("10.3 How to Run the Application", h2_style))
    story.append(Paragraph("Open the Visual Studio Code terminal and execute the self-contained build-and-run script:", body_style))
    story.append(Paragraph("powershell -ExecutionPolicy Bypass -File .\\run.ps1", code_style))
    story.append(Paragraph("This will download the JDK-17 compile environment, pull the Maven dependencies, execute the 16 tests, and start Tomcat on port `8080`.", body_style))

    story.append(Paragraph("10.4 Accessing the Interfaces", h2_style))
    story.append(Paragraph("• <b>Help Desk Command Center</b>: http://localhost:8080/", bullet_style))
    story.append(Paragraph("• <b>In-Memory H2 Database Console</b>: http://localhost:8080/h2-console (JDBC URL: `jdbc:h2:mem:ticketdb`, User: `sa`, Pass: [blank])", bullet_style))
    story.append(PageBreak())

    # ==========================================
    # PAGE 14: APPLICATION SCREENSHOTS
    # ==========================================
    story.append(Paragraph("11. Application Screenshots", h1_style))
    story.append(Paragraph(
        "Below are references and placeholder guides demonstrating the main functional layout screens of the Customer Support Ticket System:",
        body_style
    ))
    
    story.append(Paragraph("11.1 SupportHub Command Center Dashboard View", h2_style))
    story.append(Paragraph("<i>This screen displays the dynamic operational cards (Total, Open, Assigned, In Progress, Resolved, and Closed counters) along with the horizontal status ratio charts (styled in matching gradient track fills). Below the chart, columns display current tickets grouped under active headers.</i>", body_style))
    story.append(Paragraph("[ Placeholder: SupportHub Dashboard View Screen Grab ]", ParagraphStyle('PlaceholderStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, textColor=colors.HexColor('#5B6570'), alignment=TA_CENTER, spaceAfter=15)))

    story.append(Paragraph("11.2 Tickets Registry View", h2_style))
    story.append(Paragraph("<i>Displays the complete search ledger table containing rows from Ticket #101 to #108. Shows Ticket Details, Priority badges (Critical/High/Medium/Low), Status badges, Requesters, Assigned Agents, and action buttons.</i>", body_style))
    story.append(Paragraph("[ Placeholder: Tickets Registry View Screen Grab ]", ParagraphStyle('PlaceholderStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, textColor=colors.HexColor('#5B6570'), alignment=TA_CENTER, spaceAfter=15)))

    story.append(Paragraph("11.3 File Support Request (Creation Modal)", h2_style))
    story.append(Paragraph("<i>The dialog box launched by clicking 'New Ticket'. The dropdown fields pull valid Customer names dynamically. Forms enforce mandatory client validation constraints on submission.</i>", body_style))
    story.append(Paragraph("[ Placeholder: New Ticket Creation Modal Screen Grab ]", ParagraphStyle('PlaceholderStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, textColor=colors.HexColor('#5B6570'), alignment=TA_CENTER, spaceAfter=15)))

    story.append(Paragraph("11.4 Ticket Status Management Actions", h2_style))
    story.append(Paragraph("<i>Demonstrates the context-specific action buttons displayed for each row: Open tickets show 'Assign Agent' (which pops up the dropdown containing valid database agents); Assigned tickets show 'Start Work' and 'Reassign'; In Progress shows 'Resolve'; and Resolved shows 'Close'. Closed tickets show a locked status indicator.</i>", body_style))
    story.append(Paragraph("[ Placeholder: Status Management Buttons Detail Screen Grab ]", ParagraphStyle('PlaceholderStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, textColor=colors.HexColor('#5B6570'), alignment=TA_CENTER, spaceAfter=15)))
    story.append(PageBreak())

    # ==========================================
    # PAGE 15: FUTURE ENHANCEMENTS
    # ==========================================
    story.append(Paragraph("12. Possible Future Enhancements", h1_style))
    story.append(Paragraph(
        "To expand this local help desk portal into an enterprise-level SaaS platform, the following features can be added in subsequent iterations:",
        body_style
    ))
    story.append(Paragraph("• <b>User Authentication & Role-Based Access (RBAC)</b>: Integrate Spring Security and JWT. Customers can only view and update their own filed tickets, Agents can edit tickets assigned to them, and Admins have permission overrides.", bullet_style))
    story.append(Paragraph("• <b>Service Level Agreement (SLA) Tracker</b>: Add threshold timers based on priority. For example, a CRITICAL ticket must be resolved within 4 hours; failing this raises escalation alerts in the database.", bullet_style))
    story.append(Paragraph("• <b>Conversational Comments Log</b>: Add a history log table. Agents and customers can post comments and update notes within a ticket, preserving a conversation audit trail.", bullet_style))
    story.append(Paragraph("• <b>Notification Triggers & Email Service</b>: Integrate SMTP. The system will automatically dispatch email notifications to customers when their ticket status changes (e.g. Assigned or Resolved).", bullet_style))
    story.append(Paragraph("• <b>Production Database & Containerization</b>: Connect to PostgreSQL for persistent data storage and create a multi-stage Dockerfile for containerized deployment across AWS/GCP cloud containers.", bullet_style))
    
    story.append(Spacer(1, 20))
    story.append(Paragraph("13. Appendix: Handover Verification", h2_style))
    story.append(Paragraph(
        "This project has been compiled, test-verified (all 16 JUnit assertions passed), and successfully pushed to the repository main branch at: <b>https://github.com/Gayathri971/Customer-Support-Ticket-System.git</b>.",
        body_style
    ))
    
    # Compile document
    doc.build(story, canvasmaker=NumberedCanvas)

if __name__ == "__main__":
    build_pdf()
