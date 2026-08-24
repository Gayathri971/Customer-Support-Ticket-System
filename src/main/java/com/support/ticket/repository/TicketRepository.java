package com.support.ticket.repository;

import com.support.ticket.model.Ticket;
import com.support.ticket.model.TicketPriority;
import com.support.ticket.model.TicketStatus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * Spring Data JPA Repository for Ticket entity.
 */
@Repository
public interface TicketRepository extends JpaRepository<Ticket, Long> {

    /**
     * Count tickets by their status.
     */
    long countByStatus(TicketStatus status);

    /**
     * Dynamic search and filtering query.
     * Evaluates null arguments as wildcards so users can filter by any combination of:
     * - Status
     * - Priority
     * - Assigned Agent ID
     * - Text search (searches inside title and description case-insensitively)
     */
    @Query("SELECT t FROM Ticket t WHERE " +
            "(:status IS NULL OR t.status = :status) AND " +
            "(:priority IS NULL OR t.priority = :priority) AND " +
            "(:agentId IS NULL OR t.agent.id = :agentId) AND " +
            "(:query IS NULL OR LOWER(t.title) LIKE LOWER(CONCAT('%', :query, '%')) " +
            "OR LOWER(t.description) LIKE LOWER(CONCAT('%', :query, '%')))")
    List<Ticket> searchTickets(
            @Param("status") TicketStatus status,
            @Param("priority") TicketPriority priority,
            @Param("agentId") Long agentId,
            @Param("query") String query
    );
}
