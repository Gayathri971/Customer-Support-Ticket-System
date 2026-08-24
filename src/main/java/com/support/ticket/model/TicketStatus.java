package com.support.ticket.model;

/**
 * Enum representing the workflow states of a Customer Support Ticket.
 * Workflow transitions: OPEN -> ASSIGNED -> IN_PROGRESS -> RESOLVED -> CLOSED
 */
public enum TicketStatus {
    OPEN,
    ASSIGNED,
    IN_PROGRESS,
    RESOLVED,
    CLOSED
}
