package com.support.ticket.dto;

/**
 * Data Transfer Object containing ticket counts by status for the dashboard.
 */
public class DashboardStats {
    private long total;
    private long open;
    private long assigned;
    private long inProgress;
    private long resolved;
    private long closed;

    public DashboardStats(long total, long open, long assigned, long inProgress, long resolved, long closed) {
        this.total = total;
        this.open = open;
        this.assigned = assigned;
        this.inProgress = inProgress;
        this.resolved = resolved;
        this.closed = closed;
    }

    // Getters
    public long getTotal() {
        return total;
    }

    public long getOpen() {
        return open;
    }

    public long getAssigned() {
        return assigned;
    }

    public long getInProgress() {
        return inProgress;
    }

    public long getResolved() {
        return resolved;
    }

    public long getClosed() {
        return closed;
    }
}
