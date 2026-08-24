package com.support.ticket.service;

import com.support.ticket.dto.DashboardStats;
import com.support.ticket.dto.TicketRequest;
import com.support.ticket.exception.InvalidTransitionException;
import com.support.ticket.model.*;
import com.support.ticket.repository.AgentRepository;
import com.support.ticket.repository.CustomerRepository;
import com.support.ticket.repository.TicketRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * Service class handling the business logic for Customer Support Tickets.
 * Enforces validation and status transition rules.
 */
@Service
public class TicketService {

    private final TicketRepository ticketRepository;
    private final CustomerRepository customerRepository;
    private final AgentRepository agentRepository;

    public TicketService(TicketRepository ticketRepository,
                         CustomerRepository customerRepository,
                         AgentRepository agentRepository) {
        this.ticketRepository = ticketRepository;
        this.customerRepository = customerRepository;
        this.agentRepository = agentRepository;
    }

    /**
     * Create a new ticket.
     * Initial status is always OPEN.
     */
    @Transactional
    public Ticket createTicket(TicketRequest request) {
        // Validate mandatory fields
        if (request.getCustomerId() == null) {
            throw new IllegalArgumentException("Customer ID is mandatory");
        }
        if (request.getTitle() == null || request.getTitle().trim().isEmpty()) {
            throw new IllegalArgumentException("Ticket title is mandatory");
        }
        if (request.getDescription() == null || request.getDescription().trim().isEmpty()) {
            throw new IllegalArgumentException("Ticket description is mandatory");
        }
        if (request.getPriority() == null || request.getPriority().trim().isEmpty()) {
            throw new IllegalArgumentException("Ticket priority is mandatory");
        }

        // Validate customer existence
        Customer customer = customerRepository.findById(request.getCustomerId())
                .orElseThrow(() -> new IllegalArgumentException("Customer not found with ID: " + request.getCustomerId()));

        // Parse and validate priority
        TicketPriority priority;
        try {
            priority = TicketPriority.valueOf(request.getPriority().toUpperCase());
        } catch (IllegalArgumentException e) {
            throw new IllegalArgumentException("Invalid priority. Allowed values: LOW, MEDIUM, HIGH, CRITICAL");
        }

        Ticket ticket = new Ticket();
        ticket.setTitle(request.getTitle());
        ticket.setDescription(request.getDescription());
        ticket.setPriority(priority);
        ticket.setStatus(TicketStatus.OPEN); // Default initial status
        ticket.setCustomer(customer);
        ticket.setAgent(null); // Unassigned initially

        return ticketRepository.save(ticket);
    }

    /**
     * Retrieve a ticket by ID.
     */
    @Transactional(readOnly = true)
    public Ticket getTicketById(Long id) {
        return ticketRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Ticket not found with ID: " + id));
    }

    /**
     * Retrieve all tickets.
     */
    @Transactional(readOnly = true)
    public List<Ticket> getAllTickets() {
        return ticketRepository.findAll();
    }

    /**
     * Assign a ticket to a support agent.
     * Transitions status from OPEN to ASSIGNED.
     */
    @Transactional
    public Ticket assignTicket(Long ticketId, Long agentId) {
        Ticket ticket = getTicketById(ticketId);
        Agent agent = agentRepository.findById(agentId)
                .orElseThrow(() -> new IllegalArgumentException("Agent not found with ID: " + agentId));

        // Validate state transition rules
        validateTransition(ticket.getStatus(), TicketStatus.ASSIGNED);

        ticket.setAgent(agent);
        ticket.setStatus(TicketStatus.ASSIGNED);

        return ticketRepository.save(ticket);
    }

    /**
     * Resolve a ticket.
     * Transitions status from ASSIGNED or IN_PROGRESS to RESOLVED.
     */
    @Transactional
    public Ticket resolveTicket(Long id) {
        Ticket ticket = getTicketById(id);

        // Validate state transition rules
        validateTransition(ticket.getStatus(), TicketStatus.RESOLVED);

        ticket.setStatus(TicketStatus.RESOLVED);

        return ticketRepository.save(ticket);
    }

    /**
     * Close a ticket.
     * Transitions status to CLOSED.
     */
    @Transactional
    public Ticket closeTicket(Long id) {
        Ticket ticket = getTicketById(id);

        // Validate state transition rules
        validateTransition(ticket.getStatus(), TicketStatus.CLOSED);

        ticket.setStatus(TicketStatus.CLOSED);

        return ticketRepository.save(ticket);
    }

    /**
     * Update the status of a ticket (general transition support, e.g., to IN_PROGRESS).
     */
    @Transactional
    public Ticket updateTicketStatus(Long id, TicketStatus newStatus) {
        Ticket ticket = getTicketById(id);

        // Validate state transition rules
        validateTransition(ticket.getStatus(), newStatus);

        // Additional Rule: Can't transition to ASSIGNED without an agent
        if (newStatus == TicketStatus.ASSIGNED && ticket.getAgent() == null) {
            throw new InvalidTransitionException("Cannot transition ticket to ASSIGNED status without an assigned agent.");
        }

        ticket.setStatus(newStatus);
        return ticketRepository.save(ticket);
    }

    /**
     * Search and filter tickets.
     */
    @Transactional(readOnly = true)
    public List<Ticket> searchTickets(TicketStatus status, TicketPriority priority, Long agentId, String query) {
        return ticketRepository.searchTickets(status, priority, agentId, query);
    }

    /**
     * Retrieve statistics count for the dashboard.
     */
    @Transactional(readOnly = true)
    public DashboardStats getDashboardStats() {
        long total = ticketRepository.count();
        long open = ticketRepository.countByStatus(TicketStatus.OPEN);
        long assigned = ticketRepository.countByStatus(TicketStatus.ASSIGNED);
        long inProgress = ticketRepository.countByStatus(TicketStatus.IN_PROGRESS);
        long resolved = ticketRepository.countByStatus(TicketStatus.RESOLVED);
        long closed = ticketRepository.countByStatus(TicketStatus.CLOSED);

        return new DashboardStats(total, open, assigned, inProgress, resolved, closed);
    }

    /**
     * Enforces the business rules for valid status transitions.
     * Workflow: OPEN -> ASSIGNED -> IN_PROGRESS -> RESOLVED -> CLOSED
     */
    private void validateTransition(TicketStatus current, TicketStatus target) {
        // Rule: If current status is already the target, skip checks (no-op)
        if (current == target) {
            return;
        }

        // Rule: A closed ticket can never be modified or transitioned to any other state
        if (current == TicketStatus.CLOSED) {
            throw new InvalidTransitionException("Operation not allowed: A CLOSED ticket cannot be reopened or modified.");
        }

        switch (current) {
            case OPEN:
                if (target != TicketStatus.ASSIGNED) {
                    throw new InvalidTransitionException("Invalid transition: An OPEN ticket can only transition to ASSIGNED.");
                }
                break;
            case ASSIGNED:
                if (target != TicketStatus.IN_PROGRESS) {
                    throw new InvalidTransitionException("Invalid transition: An ASSIGNED ticket can only transition to IN_PROGRESS.");
                }
                break;
            case IN_PROGRESS:
                if (target != TicketStatus.RESOLVED) {
                    throw new InvalidTransitionException("Invalid transition: An IN_PROGRESS ticket can only transition to RESOLVED.");
                }
                break;
            case RESOLVED:
                if (target != TicketStatus.CLOSED) {
                    throw new InvalidTransitionException("Invalid transition: A RESOLVED ticket can only transition to CLOSED.");
                }
                break;
            default:
                throw new IllegalStateException("Unexpected status value: " + current);
        }
    }
}
