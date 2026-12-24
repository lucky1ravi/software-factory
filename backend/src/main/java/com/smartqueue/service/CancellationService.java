package com.smartqueue.service;
import com.smartqueue.model.*;
import com.smartqueue.model.TokenCancellation.Reason;
import com.smartqueue.repo.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import java.time.*;
import java.util.*;

/** What customers' own cancellations leave behind: the saved reason, and today's counts for each branch. */
@Service
public class CancellationService {
    public record BranchCounts(String branchName, long waitedTooLong, long plansChanged, long bookedByMistake, long other, long noReasonGiven) {}
    public record TodaysCounts(LocalDate date, List<BranchCounts> branches) {}

    private final TokenCancellationRepository cancellations;
    private final CancellationLogRepository log;
    private final BranchRepository branches;
    private final ZoneId branchZone;

    public CancellationService(TokenCancellationRepository cancellations, CancellationLogRepository log, BranchRepository branches,
                               @Value("${app.branch-time-zone:Asia/Kolkata}") String branchZone) {
        this.cancellations = cancellations; this.log = log; this.branches = branches;
        this.branchZone = ZoneId.of(branchZone);
    }

    /** Null means "No reason given". The refusal never repeats what was sent. */
    static Reason parseReason(String code) {
        if (code == null) return null;
        return Arrays.stream(Reason.values()).filter(r -> r.name().equals(code)).findAny()
                .orElseThrow(() -> ApiException.bad("Unknown cancellation reason"));
    }

    /** Only for a token that its own customer cancels, inside the transaction that cancels it. */
    void save(QueueToken token, Long accountId, Reason reason) {
        TokenCancellation c = new TokenCancellation();
        c.setToken(token); c.setReason(reason);
        cancellations.save(c);
        if (reason == null) return;
        CancellationLog entry = new CancellationLog();
        entry.setAccountId(accountId); entry.setTokenId(token.getId());
        log.save(entry);
    }

    public TodaysCounts todaysCounts(Long organizationId) {
        LocalDate today = LocalDate.now(branchZone);
        Map<Long, Map<Optional<Reason>, Long>> byBranch = new HashMap<>();
        for (var row : cancellations.countByBranchAndReason(organizationId,
                today.atStartOfDay(branchZone).toInstant(), today.plusDays(1).atStartOfDay(branchZone).toInstant()))
            byBranch.computeIfAbsent(row.getBranchId(), id -> new HashMap<>()).put(Optional.ofNullable(row.getReason()), row.getTotal());
        return new TodaysCounts(today, branches.findByOrganizationIdOrderByName(organizationId).stream()
                .map(b -> branchCounts(b.getName(), byBranch.getOrDefault(b.getId(), Map.of()))).toList());
    }

    private static BranchCounts branchCounts(String name, Map<Optional<Reason>, Long> counts) {
        return new BranchCounts(name,
                counts.getOrDefault(Optional.of(Reason.WAITED_TOO_LONG), 0L),
                counts.getOrDefault(Optional.of(Reason.PLANS_CHANGED), 0L),
                counts.getOrDefault(Optional.of(Reason.BOOKED_BY_MISTAKE), 0L),
                counts.getOrDefault(Optional.of(Reason.OTHER), 0L),
                counts.getOrDefault(Optional.<Reason>empty(), 0L));
    }
}
