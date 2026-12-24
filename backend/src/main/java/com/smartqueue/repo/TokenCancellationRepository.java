package com.smartqueue.repo;
import com.smartqueue.model.TokenCancellation;
import org.springframework.data.jpa.repository.JpaRepository;
public interface TokenCancellationRepository extends JpaRepository<TokenCancellation, Long> {
}
