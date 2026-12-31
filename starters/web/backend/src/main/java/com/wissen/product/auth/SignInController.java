package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.web.AppException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.io.Serializable;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/sign-in")
@RequiredArgsConstructor
public class SignInController {

    /**
     * Between the password and the code, a person isn't signed in yet. A new key waits
     * here until it has given a right code. Once the password, the phone or a reset has
     * changed the account elsewhere, `resets` doesn't fit any more: the person starts again.
     */
    record Pending(UUID companyId, UUID id, int resets, SignInService.Next next, Instant until,
            String newSecret) implements Serializable {
    }

    record Credentials(@NotBlank @Size(max = 200) String email, @NotBlank @Size(max = 200) String password) {
    }

    record NewPassword(@NotBlank @Size(max = 200) String password) {
    }

    record Code(@NotBlank @Pattern(regexp = "[0-9]{6}") String code) {
    }

    record Recovery(@NotBlank @Size(max = 100) String code) {
    }

    record Step(SignInService.Next next) {
    }

    /** What the sign-in screen offers, and the step that a company sign-in left open. */
    record Options(boolean passwordReset, boolean companySignIn, SignInService.Next next) {
    }

    /** New recovery codes are shown once, right after a phone was set up. */
    record SignedIn(List<String> recoveryCodes) {
    }

    private static final String PENDING = "pending-sign-in";
    private static final long MINUTES_TO_FINISH = 10;

    private final SignInService signIn;
    private final SignedInSessions sessions;
    private final PasswordReset passwordReset;
    private final ProductProperties settings;

    @GetMapping("/options")
    Options options(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        Object stored = session == null ? null : session.getAttribute(PENDING);
        SignInService.Next next = stored instanceof Pending pending && pending.until().isAfter(Instant.now())
                ? pending.next()
                : null;
        return new Options(passwordReset.isSetUp(), StringUtils.hasText(settings.sso().issuer()), next);
    }

    @PostMapping
    Step password(@Valid @RequestBody Credentials credentials, HttpServletRequest request) {
        Account account = signIn.checkPassword(credentials.email(), credentials.password());
        HttpSession old = request.getSession(false);
        if (old != null) {
            old.invalidate();
        }
        SignInService.Next next = account.mustChangePassword()
                ? SignInService.Next.NEW_PASSWORD
                : codeStep(account);
        keep(request.getSession(true), account, next);
        return new Step(next);
    }

    @PostMapping("/new-password")
    Step newPassword(@Valid @RequestBody NewPassword body, HttpSession session) {
        Account account = signIn.changePassword(waiting(session, SignInService.Next.NEW_PASSWORD),
                body.password());
        SignInService.Next next = codeStep(account);
        keep(session, account, next);
        return new Step(next);
    }

    @GetMapping("/code-setup")
    SignInService.Setup codeSetup(HttpSession session) {
        Account account = waiting(session, SignInService.Next.SET_UP_CODE);
        SignInService.Setup setup = signIn.newSecondFactor(account);
        Pending pending = (Pending) session.getAttribute(PENDING);
        session.setAttribute(PENDING, new Pending(pending.companyId(), pending.id(), pending.resets(),
                pending.next(), pending.until(), setup.secret()));
        return setup;
    }

    @PostMapping("/code")
    SignedIn code(@Valid @RequestBody Code body, HttpServletRequest request,
            HttpServletResponse response) {
        HttpSession session = request.getSession(false);
        Account account = waiting(session, SignInService.Next.SET_UP_CODE, SignInService.Next.CODE);
        Pending pending = (Pending) session.getAttribute(PENDING);
        List<String> recoveryCodes = List.of();
        if (pending.next() == SignInService.Next.CODE) {
            signIn.checkCode(account, body.code());
        } else if (pending.newSecret() != null) {
            recoveryCodes = RecoveryCodes.fresh();
            account = signIn.confirmSecondFactor(account, pending.newSecret(), body.code(), recoveryCodes);
        } else {
            throw startAgain();
        }
        session.removeAttribute(PENDING);
        sessions.open(account, request, response);
        return new SignedIn(recoveryCodes);
    }

    @PostMapping("/recovery")
    Step recovery(@Valid @RequestBody Recovery body, HttpSession session) {
        Account account = waiting(session, SignInService.Next.CODE);
        signIn.useRecoveryCode(account, body.code());
        keep(session, account, SignInService.Next.SET_UP_CODE);
        return new Step(SignInService.Next.SET_UP_CODE);
    }

    static SignInService.Next codeStep(Account account) {
        return account.secondFactorConfirmed() ? SignInService.Next.CODE : SignInService.Next.SET_UP_CODE;
    }

    static void keep(HttpSession session, Account account, SignInService.Next next) {
        Instant until = Instant.now().plusSeconds(MINUTES_TO_FINISH * 60);
        session.setAttribute(PENDING, new Pending(account.companyId(), account.id(),
                account.signInResets(), next, until, null));
    }

    private Account waiting(HttpSession session, SignInService.Next... allowed) {
        Object stored = session == null ? null : session.getAttribute(PENDING);
        if (stored instanceof Pending pending
                && pending.until().isAfter(Instant.now())
                && List.of(allowed).contains(pending.next())) {
            return signIn.current(pending.companyId(), pending.id())
                    .filter(account -> account.signInResets() == pending.resets())
                    .orElseThrow(SignInController::startAgain);
        }
        throw startAgain();
    }

    private static AppException startAgain() {
        return new AppException(HttpStatus.UNAUTHORIZED, "Sign in with your password again.");
    }
}
