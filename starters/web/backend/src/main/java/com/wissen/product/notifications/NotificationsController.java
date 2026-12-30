package com.wissen.product.notifications;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.notifications.Notifications.Line;
import com.wissen.product.web.PageOf;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** Everyone sees only their own. */
@RestController
@RequestMapping("/api/notifications")
@RequiredArgsConstructor
public class NotificationsController {

    /** What the bell shows: how many are new, and the newest few. */
    record Latest(long fresh, List<Line> rows) {
    }

    record UpTo(long upTo) {
    }

    private static final int MOST_NEW = 6;
    private static final int LEAST_SEEN = 2;

    private final CompanyScope scope;
    private final Notifications notifications;

    @GetMapping("/latest")
    Latest latest(@AuthenticationPrincipal SignedInUser user) {
        return scope.call(user.companyId(), () -> {
            List<Line> fresh = notifications.newest(user.id(), false, MOST_NEW);
            int room = Math.max(LEAST_SEEN, MOST_NEW + 1 - fresh.size());
            List<Line> seen = notifications.newest(user.id(), true, room);
            return new Latest(notifications.fresh(user.id()), Stream.concat(fresh.stream(), seen.stream()).toList());
        });
    }

    @GetMapping("/page")
    PageOf<Line> page(@AuthenticationPrincipal SignedInUser user,
            @RequestParam(defaultValue = "") String search,
            @RequestParam(defaultValue = "all") String view,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "25") int size) {
        int rows = PageOf.size(size);
        return scope.call(user.companyId(), () -> {
            long all = notifications.all(user.id());
            long fresh = notifications.fresh(user.id());
            long found = notifications.count(user.id(), search, view);
            int shown = PageOf.page(page, rows, found);
            return new PageOf<>(notifications.page(user.id(), search, view, shown, rows), found, all,
                    shown, rows, Map.of("all", all, "new", fresh, "earlier", all - fresh));
        });
    }

    @PostMapping("/{id}/seen")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void seen(@AuthenticationPrincipal SignedInUser user, @PathVariable long id) {
        scope.run(user.companyId(), () -> notifications.seen(user.id(), id, id));
    }

    @PostMapping("/seen")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void allSeen(@AuthenticationPrincipal SignedInUser user, @RequestBody UpTo wanted) {
        scope.run(user.companyId(), () -> notifications.seen(user.id(), 0, wanted.upTo()));
    }
}
