package com.wissen.product.auth;

import com.wissen.product.account.AccountRepository;
import com.wissen.product.data.CompanyScope;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/** Ends a session at once when the account was switched off, reset, or given another role. */
@Component
@RequiredArgsConstructor
public class ActiveAccountFilter extends OncePerRequestFilter {

    private final CompanyScope scope;
    private final AccountRepository accounts;

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        Authentication current = SecurityContextHolder.getContext().getAuthentication();
        if (current != null && current.getPrincipal() instanceof SignedInUser user && !stillValid(user)) {
            SecurityContextHolder.clearContext();
            HttpSession session = request.getSession(false);
            if (session != null) {
                session.invalidate();
            }
        }
        chain.doFilter(request, response);
    }

    private boolean stillValid(SignedInUser user) {
        return scope.call(user.companyId(), () -> accounts.byId(user.id())
                .filter(account -> account.active() && account.role() == user.role()
                        && account.signInResets() == user.signInResets())
                .isPresent());
    }
}
