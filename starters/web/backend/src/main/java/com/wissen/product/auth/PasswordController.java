package com.wissen.product.auth;

import com.wissen.product.web.AppException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** A signed-in person's own password, and their other devices. Both end every other session. */
@RestController
@RequiredArgsConstructor
class PasswordController {

    record Changed(@NotBlank @Size(max = 200) String current, @NotBlank @Size(max = 200) String password) {
    }

    private final SignInService signIn;
    private final SignedInSessions sessions;

    @PutMapping("/api/me/password")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void change(@AuthenticationPrincipal SignedInUser user, @Valid @RequestBody Changed changed,
            HttpServletRequest request, HttpServletResponse response) {
        signIn.changeOwnPassword(user.companyId(), user.id(), changed.current(), changed.password());
        stay(user, request, response);
    }

    @PostMapping("/api/me/sign-out-elsewhere")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void elsewhere(@AuthenticationPrincipal SignedInUser user, HttpServletRequest request,
            HttpServletResponse response) {
        signIn.endSessions(user.companyId(), user.id());
        stay(user, request, response);
    }

    /** Only this browser goes on. */
    private void stay(SignedInUser user, HttpServletRequest request, HttpServletResponse response) {
        // A caller without a session, such as a test, gets one here.
        request.getSession(true);
        sessions.open(signIn.current(user.companyId(), user.id())
                .orElseThrow(() -> new AppException(HttpStatus.UNAUTHORIZED, "Sign in again.")), request, response);
    }
}
