package com.support.ticket.controller;

import com.support.ticket.dto.DashboardStats;
import com.support.ticket.dto.TicketRequest;
import com.support.ticket.model.Agent;
import com.support.ticket.model.Customer;
import com.support.ticket.model.Ticket;
import com.support.ticket.model.TicketPriority;
import com.support.ticket.model.TicketStatus;
import com.support.ticket.repository.AgentRepository;
import com.support.ticket.repository.CustomerRepository;
import com.support.ticket.service.TicketService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * Controller exposing REST API endpoints for Ticket Management operations.
 */
@RestController
@RequestMapping("/api")
public class TicketController {

    private final TicketService ticketService;
    private final AgentRepository agentRepository;
    private final CustomerRepository customerRepository;

    public TicketController(TicketService ticketService,
                            AgentRepository agentRepository,
                            CustomerRepository customerRepository) {
        this.ticketService = ticketService;
        this.agentRepository = agentRepository;
        this.customerRepository = customerRepository;
    }

    /**
     * POST /api/tickets : Create a new ticket
     */
    @PostMapping("/tickets")
    public ResponseEntity<Ticket> createTicket(@Valid @RequestBody TicketRequest request) {
        Ticket created = ticketService.createTicket(request);
        return new ResponseEntity<>(created, HttpStatus.CREATED);
    }

    /**
     * GET /api/tickets : List all tickets
     */
    @GetMapping("/tickets")
    public ResponseEntity<List<Ticket>> getAllTickets() {
        return ResponseEntity.ok(ticketService.getAllTickets());
    }

    /**
     * GET /api/tickets/{id} : Get ticket details by ID
     */
    @GetMapping("/tickets/{id}")
    public ResponseEntity<Ticket> getTicketById(@PathVariable Long id) {
        return ResponseEntity.ok(ticketService.getTicketById(id));
    }

    /**
     * PUT /api/tickets/{id}/assign : Assign a ticket to an agent
     */
    @PutMapping("/tickets/{id}/assign")
    public ResponseEntity<Ticket> assignTicket(@PathVariable Long id, @RequestParam Long agentId) {
        Ticket updated = ticketService.assignTicket(id, agentId);
        return ResponseEntity.ok(updated);
    }

    /**
     * PUT /api/tickets/{id}/resolve : Resolve a ticket
     */
    @PutMapping("/tickets/{id}/resolve")
    public ResponseEntity<Ticket> resolveTicket(@PathVariable Long id) {
        Ticket updated = ticketService.resolveTicket(id);
        return ResponseEntity.ok(updated);
    }

    /**
     * PUT /api/tickets/{id}/close : Close a ticket
     */
    @PutMapping("/tickets/{id}/close")
    public ResponseEntity<Ticket> closeTicket(@PathVariable Long id) {
        Ticket updated = ticketService.closeTicket(id);
        return ResponseEntity.ok(updated);
    }

    /**
     * PUT /api/tickets/{id}/status : Update status directly (e.g. to IN_PROGRESS)
     */
    @PutMapping("/tickets/{id}/status")
    public ResponseEntity<Ticket> updateStatus(@PathVariable Long id, @RequestParam TicketStatus status) {
        Ticket updated = ticketService.updateTicketStatus(id, status);
        return ResponseEntity.ok(updated);
    }

    /**
     * GET /api/tickets/search : Search and filter tickets
     */
    @GetMapping("/tickets/search")
    public ResponseEntity<List<Ticket>> searchTickets(
            @RequestParam(required = false) TicketStatus status,
            @RequestParam(required = false) TicketPriority priority,
            @RequestParam(required = false) Long agentId,
            @RequestParam(required = false) String query) {
        List<Ticket> filtered = ticketService.searchTickets(status, priority, agentId, query);
        return ResponseEntity.ok(filtered);
    }

    /**
     * GET /api/tickets/dashboard : Fetch dashboard ticket status count statistics
     */
    @GetMapping("/tickets/dashboard")
    public ResponseEntity<DashboardStats> getDashboardStats() {
        return ResponseEntity.ok(ticketService.getDashboardStats());
    }

    /**
     * GET /api/agents : List all agents (for dropdown list dynamically populated in UI)
     */
    @GetMapping("/agents")
    public ResponseEntity<List<Agent>> getAllAgents() {
        return ResponseEntity.ok(agentRepository.findAll());
    }

    /**
     * GET /api/customers : List all customers (for dropdown list dynamically populated in UI)
     */
    @GetMapping("/customers")
    public ResponseEntity<List<Customer>> getAllCustomers() {
        return ResponseEntity.ok(customerRepository.findAll());
    }
}
