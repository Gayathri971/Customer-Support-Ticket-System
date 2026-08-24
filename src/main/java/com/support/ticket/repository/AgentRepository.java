package com.support.ticket.repository;

import com.support.ticket.model.Agent;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

/**
 * Spring Data JPA Repository for Agent entity.
 */
@Repository
public interface AgentRepository extends JpaRepository<Agent, Long> {
}
