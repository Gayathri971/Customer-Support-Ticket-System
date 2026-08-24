package com.support.ticket.service;

import com.support.ticket.dto.TicketRequest;
import com.support.ticket.exception.InvalidTransitionException;
import com.support.ticket.model.Agent;
import com.support.ticket.model.Customer;
import com.support.ticket.model.Ticket;
import com.support.ticket.model.TicketPriority;
import com.support.ticket.model.TicketStatus;
import com.support.ticket.repository.AgentRepository;
import com.support.ticket.repository.CustomerRepository;
import com.support.ticket.repository.TicketRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class TicketServiceTest {

    @Mock
    private TicketRepository ticketRepository;

    @Mock
    private CustomerRepository customerRepository;

    @Mock
    private AgentRepository agentRepository;

    @InjectMocks
    private TicketService ticketService;

    private Customer mockCustomer;
    private Agent mockAgent;
    private Ticket mockTicket;

    @BeforeEach
    void setUp() {
        mockCustomer = new Customer("Rahul Sharma", "rahul.sharma@example.com");
        mockCustomer.setId(1L);

        mockAgent = new Agent("Priya Reddy", "priya.reddy@support.com");
        mockAgent.setId(10L);

        mockTicket = new Ticket();
        mockTicket.setId(100L);
        mockTicket.setTitle("Sample Issue");
        mockTicket.setDescription("Something is broken");
        mockTicket.setPriority(TicketPriority.HIGH);
        mockTicket.setStatus(TicketStatus.OPEN);
        mockTicket.setCustomer(mockCustomer);
    }

    // ==========================================
    // 1. TICKET CREATION TESTS
    // ==========================================

    @Test
    void shouldCreateTicketSuccessfully() {
        // Arrange
        TicketRequest request = new TicketRequest();
        request.setCustomerId(1L);
        request.setTitle("Sample Issue");
        request.setDescription("Something is broken");
        request.setPriority("HIGH");

        when(customerRepository.findById(1L)).thenReturn(Optional.of(mockCustomer));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act
        Ticket result = ticketService.createTicket(request);

        // Assert
        assertNotNull(result);
        assertEquals("Sample Issue", result.getTitle());
        assertEquals("Something is broken", result.getDescription());
        assertEquals(TicketStatus.OPEN, result.getStatus());
        assertEquals(TicketPriority.HIGH, result.getPriority());
        assertEquals(mockCustomer, result.getCustomer());
        assertNull(result.getAgent());
        verify(customerRepository, times(1)).findById(1L);
        verify(ticketRepository, times(1)).save(any(Ticket.class));
    }

    @Test
    void shouldFailToCreateTicketWhenMandatoryFieldIsMissing() {
        // Arrange: Missing Customer ID (mandatory field)
        TicketRequest request = new TicketRequest();
        request.setCustomerId(null);
        request.setTitle("Sample Issue");
        request.setDescription("Something is broken");
        request.setPriority("HIGH");

        // Act & Assert: Service layer throws IllegalArgumentException when customerId is null
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, 
            () -> ticketService.createTicket(request));
        assertTrue(ex.getMessage().contains("Customer ID is mandatory"));
        verify(ticketRepository, never()).save(any(Ticket.class));
    }

    // ==========================================
    // 2. TICKET ASSIGNMENT TESTS
    // ==========================================

    @Test
    void shouldAssignTicketToValidAgentSuccessfully() {
        // Arrange
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(agentRepository.findById(10L)).thenReturn(Optional.of(mockAgent));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act
        Ticket result = ticketService.assignTicket(100L, 10L);

        // Assert
        assertNotNull(result);
        assertEquals(TicketStatus.ASSIGNED, result.getStatus());
        assertEquals(mockAgent, result.getAgent());
        verify(ticketRepository, times(1)).save(any(Ticket.class));
    }

    @Test
    void shouldRejectAssignmentToNonexistentAgent() {
        // Arrange: Agent 99999 does not exist
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(agentRepository.findById(99999L)).thenReturn(Optional.empty());

        // Act & Assert
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, 
            () -> ticketService.assignTicket(100L, 99999L));
        assertTrue(ex.getMessage().contains("Agent not found with ID: 99999"));
        verify(ticketRepository, never()).save(any(Ticket.class));
        
        // Database state verification: Ticket remains unchanged
        assertEquals(TicketStatus.OPEN, mockTicket.getStatus());
        assertNull(mockTicket.getAgent());
    }

    // ==========================================
    // 3. VALID TRANSITIONS
    // ==========================================

    @Test
    void shouldAllowOpenToAssignedTransition() {
        // Arrange
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(agentRepository.findById(10L)).thenReturn(Optional.of(mockAgent));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act: Open -> Assigned (via assignment)
        Ticket result = ticketService.assignTicket(100L, 10L);

        // Assert
        assertEquals(TicketStatus.ASSIGNED, result.getStatus());
        verify(ticketRepository, times(1)).save(mockTicket);
    }

    @Test
    void shouldAllowAssignedToInProgressTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.ASSIGNED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act: Assigned -> In Progress
        Ticket result = ticketService.updateTicketStatus(100L, TicketStatus.IN_PROGRESS);

        // Assert
        assertEquals(TicketStatus.IN_PROGRESS, result.getStatus());
        verify(ticketRepository, times(1)).save(mockTicket);
    }

    @Test
    void shouldAllowInProgressToResolvedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.IN_PROGRESS);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act: In Progress -> Resolved
        Ticket result = ticketService.resolveTicket(100L);

        // Assert
        assertEquals(TicketStatus.RESOLVED, result.getStatus());
        verify(ticketRepository, times(1)).save(mockTicket);
    }

    @Test
    void shouldAllowResolvedToClosedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.RESOLVED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(ticketRepository.save(any(Ticket.class))).thenAnswer(invocation -> invocation.getArgument(0));

        // Act: Resolved -> Closed
        Ticket result = ticketService.closeTicket(100L);

        // Assert
        assertEquals(TicketStatus.CLOSED, result.getStatus());
        verify(ticketRepository, times(1)).save(mockTicket);
    }

    // ==========================================
    // 4. INVALID TRANSITIONS
    // ==========================================

    @Test
    void shouldRejectOpenToClosedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.OPEN);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert
        assertThrows(InvalidTransitionException.class, () -> ticketService.closeTicket(100L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.OPEN, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectOpenToResolvedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.OPEN);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert
        assertThrows(InvalidTransitionException.class, () -> ticketService.resolveTicket(100L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.OPEN, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectAssignedToResolvedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.ASSIGNED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert
        assertThrows(InvalidTransitionException.class, () -> ticketService.resolveTicket(100L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.ASSIGNED, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectInProgressToClosedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.IN_PROGRESS);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert
        assertThrows(InvalidTransitionException.class, () -> ticketService.closeTicket(100L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.IN_PROGRESS, mockTicket.getStatus()); // Verify database state unchanged
    }

    // ==========================================
    // 5. CLOSED TICKET REOPEN REJECTIONS
    // ==========================================

    @Test
    void shouldRejectClosedToOpenTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.CLOSED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert: CLOSED -> OPEN
        assertThrows(InvalidTransitionException.class, () -> ticketService.updateTicketStatus(100L, TicketStatus.OPEN));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.CLOSED, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectClosedToAssignedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.CLOSED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));
        when(agentRepository.findById(10L)).thenReturn(Optional.of(mockAgent));

        // Act & Assert: CLOSED -> ASSIGNED
        assertThrows(InvalidTransitionException.class, () -> ticketService.assignTicket(100L, 10L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.CLOSED, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectClosedToInProgressTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.CLOSED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert: CLOSED -> IN_PROGRESS
        assertThrows(InvalidTransitionException.class, () -> ticketService.updateTicketStatus(100L, TicketStatus.IN_PROGRESS));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.CLOSED, mockTicket.getStatus()); // Verify database state unchanged
    }

    @Test
    void shouldRejectClosedToResolvedTransition() {
        // Arrange
        mockTicket.setStatus(TicketStatus.CLOSED);
        mockTicket.setAgent(mockAgent);
        when(ticketRepository.findById(100L)).thenReturn(Optional.of(mockTicket));

        // Act & Assert: CLOSED -> RESOLVED
        assertThrows(InvalidTransitionException.class, () -> ticketService.resolveTicket(100L));
        verify(ticketRepository, never()).save(any(Ticket.class));
        assertEquals(TicketStatus.CLOSED, mockTicket.getStatus()); // Verify database state unchanged
    }
}
