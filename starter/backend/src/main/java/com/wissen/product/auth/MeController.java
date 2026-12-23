package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.account.Role;
import com.wissen.product.web.AppException;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
public class MeController {

    record Me(String name, String email, Role role) {
    }

    private final SignInService signIn;

    @GetMapping("/api/me")
    Me me(@AuthenticationPrincipal SignedInUser user) {
        Account account = signIn.current(user.companyId(), user.id())
                .orElseThrow(() -> new AppException(HttpStatus.UNAUTHORIZED, "Sign in again."));
        return new Me(account.name(), account.email(), account.role());
    }
}
