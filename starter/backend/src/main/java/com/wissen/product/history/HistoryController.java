package com.wissen.product.history;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.CompanyScope;
import java.util.List;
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
}
