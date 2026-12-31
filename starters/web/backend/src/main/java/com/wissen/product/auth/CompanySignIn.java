package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.account.AccountRepository;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.util.Locale;
import java.util.Optional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.security.web.authentication.AuthenticationSuccessHandler;
import org.springframework.stereotype.Component;

/**
 * After the company's own login said who someone is. That alone signs nobody in: the
 * person must already have an account here, with an address of the company's domain.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class CompanySignIn implements AuthenticationSuccessHandler {

    public static final String FAILED = "/#signin-failed";

    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final History history;
    private final SignedInSessions sessions;
    private final ProductProperties settings;

    @Override
    public void onAuthenticationSuccess(HttpServletRequest request, HttpServletResponse response,
            Authentication login) throws IOException {
        // What the other login handed over is not a session of this product.
        SecurityContextHolder.clearContext();
        HttpSession old = request.getSession(false);
        if (old != null) {
            old.invalidate();
        }
        Optional<Account> found = login.getPrincipal() instanceof OidcUser person
                ? accountOf(person)
                : Optional.empty();
        if (found.isEmpty()) {
            response.sendRedirect(request.getContextPath() + FAILED);
            return;
        }
        Account account = found.get();
        request.getSession(true);
        if (settings.sso().trustSecondFactor()) {
            sessions.open(account, request, response);
            scope.run(account.companyId(), () -> history.add(account.companyId(), account.id(),
                    "signed in with the company login", account.email()));
        } else {
            SignInController.keep(request.getSession(), account, SignInController.codeStep(account));
        }
        response.sendRedirect(request.getContextPath() + "/");
    }

    private Optional<Account> accountOf(OidcUser person) {
        String email = person.getEmail() == null ? "" : person.getEmail().strip().toLowerCase(Locale.ROOT);
        String domain = "@" + settings.sso().emailDomain().strip().toLowerCase(Locale.ROOT);
        boolean checked = settings.sso().trustEmail() || Boolean.TRUE.equals(person.getEmailVerified());
        if (!checked || !email.endsWith(domain)) {
            log.warn("Company sign-in refused: the address is unchecked or from another domain");
            return Optional.empty();
        }
        Optional<Account> account = accounts.companyOfEmail(email)
                .flatMap(company -> scope.call(company, () -> accounts.byEmail(email)))
                .filter(Account::active);
        if (account.isEmpty()) {
            log.warn("Company sign-in refused: no active account for that address");
        }
        return account;
    }
}
