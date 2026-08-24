package com.support.ticket.exception;

/**
 * Exception thrown when a requested ticket workflow status transition is invalid.
 */
public class InvalidTransitionException extends RuntimeException {
    
    public InvalidTransitionException(String message) {
        super(message);
    }
}
