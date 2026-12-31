package com.wissen.product.auth;

import com.wissen.product.account.Account;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.List;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.stereotype.Component;

/** The one place where a person becomes signed in. */
@Component
class SignedInSessions {

    private final SecurityContextRepository sessions = new HttpSessionSecurityContextRepository();

    void open(Account account, HttpServletRequest request, HttpServletResponse response) {
        // A new session number, so that one that was planted before is worth nothing.
        request.changeSessionId();
        SignedInUser user = new SignedInUser(account.id(), account.companyId(), account.role(),
                account.signInResets());
        SecurityContext context = SecurityContextHolder.createEmptyContext();
        context.setAuthentication(UsernamePasswordAuthenticationToken.authenticated(user, null,
                List.of(new SimpleGrantedAuthority("ROLE_" + account.role().name()))));
        SecurityContextHolder.setContext(context);
        sessions.saveContext(context, request, response);
    }
}
