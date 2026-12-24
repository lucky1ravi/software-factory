package com.smartqueue.repo;
import com.smartqueue.model.CancellationLog;
import org.springframework.data.jpa.repository.JpaRepository;
public interface CancellationLogRepository extends JpaRepository<CancellationLog, Long> {
}
