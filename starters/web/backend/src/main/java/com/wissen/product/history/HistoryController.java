package com.wissen.product.history;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.web.PageOf;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
public class HistoryController {

    private final CompanyScope scope;
    private final History history;

    @GetMapping("/api/history")
    List<History.Line> history(@AuthenticationPrincipal SignedInUser user,
            @RequestParam(required = false) Long before) {
        long from = before == null ? Long.MAX_VALUE : before;
        return scope.call(user.companyId(), () -> history.before(from));
    }

    /** The same page by page. `since` is a number of days, and 0 means everything. */
    @GetMapping("/api/history/page")
    PageOf<History.Entry> page(@AuthenticationPrincipal SignedInUser user,
            @RequestParam(defaultValue = "") String search,
            @RequestParam(defaultValue = "all") String view,
            @RequestParam(defaultValue = "0") int since,
            @RequestParam(defaultValue = "WHEN") History.Order sort,
            @RequestParam(defaultValue = "true") boolean down,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "25") int size) {
        Instant from = since > 0 ? Instant.now().minus(Duration.ofDays(since)) : null;
        History.Wanted wanted = new History.Wanted(search, view, from, sort, down);
        int rows = PageOf.size(size);
        return scope.call(user.companyId(), () -> {
            Map<String, Long> counts = history.counts();
            Long known = wanted.onlyView() ? counts.get(view) : null;
            long found = known != null ? known : history.count(wanted);
            int shown = PageOf.page(page, rows, found);
            return new PageOf<>(history.page(wanted, shown, rows), found, counts.get("all"), shown, rows, counts);
        });
    }
}
