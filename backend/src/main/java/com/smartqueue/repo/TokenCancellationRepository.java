package com.smartqueue.repo;
import com.smartqueue.model.TokenCancellation;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.time.Instant;
import java.util.List;
public interface TokenCancellationRepository extends JpaRepository<TokenCancellation, Long> {
    interface ReasonCount {
        Long getBranchId();
        TokenCancellation.Reason getReason();
        long getTotal();
    }

    @Query("select c.token.branch.id as branchId, c.reason as reason, count(c) as total from TokenCancellation c "
            + "where c.token.organization.id = :organizationId and c.cancelledAt >= :from and c.cancelledAt < :to "
            + "group by c.token.branch.id, c.reason")
    List<ReasonCount> countByBranchAndReason(@Param("organizationId") Long organizationId, @Param("from") Instant from, @Param("to") Instant to);
}
