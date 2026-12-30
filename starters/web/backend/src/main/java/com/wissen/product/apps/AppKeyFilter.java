package com.wissen.product.apps;

import com.wissen.product.account.Account;
import com.wissen.product.account.AccountRepository;
import com.wissen.product.data.CompanyScope;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpHeaders;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.filter.OncePerRequestFilter;

/**
 * Lets another app in by its key. Not a bean: it belongs to the chain for /api/apps/
 * only, and must not run for people's requests.
 */
@Slf4j
@RequiredArgsConstructor
class AppKeyFilter extends OncePerRequestFilter {

    private static final String BEARER = "Bearer ";

    private final AppLinks links;
    private final String firstAdminEmail;
    private final CompanyScope scope;
    private final AccountRepository accounts;

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        // A person's session never counts here, only the key.
        SecurityContextHolder.clearContext();
        String header = request.getHeader(HttpHeaders.AUTHORIZATION);
        if (header != null && header.startsWith(BEARER)) {
            caller(header.substring(BEARER.length())).ifPresent(app -> {
                SecurityContext context = SecurityContextHolder.createEmptyContext();
                context.setAuthentication(UsernamePasswordAuthenticationToken.authenticated(app, null,
                        List.of(new SimpleGrantedAuthority("ROLE_APP"))));
                SecurityContextHolder.setContext(context);
            });
        }
        chain.doFilter(request, response);
    }

    private Optional<CallingApp> caller(String key) {
        byte[] given = hash(key);
        for (Map.Entry<String, AppLinks.Caller> entry : links.callers().entrySet()) {
            // Compared in the same time whether the key is nearly right or not at all.
            if (MessageDigest.isEqual(given, hash(entry.getValue().key()))) {
                return linked(entry.getKey(), entry.getValue());
            }
        }
        log.warn("Refused a call from another app: unknown key");
        return Optional.empty();
    }

    private Optional<CallingApp> linked(String name, AppLinks.Caller caller) {
        String email = caller.email() == null || caller.email().isBlank()
                ? firstAdminEmail
                : caller.email();
        String wanted = email == null ? "" : email.strip().toLowerCase(Locale.ROOT);
        Optional<UUID> company = accounts.companyOfEmail(wanted);
        Optional<Account> person = company.flatMap(id -> scope.call(id,
                () -> accounts.byEmail(wanted).filter(Account::active)));
        if (person.isEmpty()) {
            log.warn("Refused the app {}: no active account answers for it", name);
        }
        return person.map(account -> new CallingApp(name, account.companyId(), account.id()));
    }

    private static byte[] hash(String key) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(key.getBytes(StandardCharsets.UTF_8));
        } catch (NoSuchAlgorithmException missing) {
            throw new IllegalStateException(missing);
        }
    }
}
