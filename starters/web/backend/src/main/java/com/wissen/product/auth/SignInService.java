package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.RecoveryCodeRepository;
import com.wissen.product.account.PasswordRules;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.web.AppException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.OptionalLong;
import java.util.UUID;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/**
 * Signing in: password, then a new password if it was set by someone else, then the
 * code from an authenticator app, or a recovery code when the phone is lost. Too many
 * wrong tries lock the account for a while.
 */
@Slf4j
@Service
public class SignInService {

    public enum Next {
        NEW_PASSWORD,
        SET_UP_CODE,
        CODE
    }

    public record Setup(String secret, String address) {
    }

    private static final int TRIES = 5;
    private static final Duration LOCKED_FOR = Duration.ofMinutes(15);
    private static final String REFUSED = "That is wrong, or the account is locked for a while.";

    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final RecoveryCodeRepository recoveryCodes;
    private final History history;
    private final PasswordEncoder passwords;
    private final SecretCipher cipher;
    private final Clock clock = Clock.systemUTC();
    // What the authenticator app shows next to the code.
    private final String product;
    // Checked for unknown addresses too, so that the time taken tells nothing.
    private final String nobody;

    public SignInService(CompanyScope scope, AccountRepository accounts,
            RecoveryCodeRepository recoveryCodes, History history,
            PasswordEncoder passwords, SecretCipher cipher,
            @Value("${spring.application.name}") String product) {
        this.scope = scope;
        this.accounts = accounts;
        this.recoveryCodes = recoveryCodes;
        this.history = history;
        this.passwords = passwords;
        this.cipher = cipher;
        this.product = URLEncoder.encode(product, StandardCharsets.UTF_8).replace("+", "%20");
        this.nobody = passwords.encode(UUID.randomUUID().toString());
    }

    public Account checkPassword(String email, String password) {
        String address = email.strip().toLowerCase(Locale.ROOT);
        Optional<Account> found = accounts.companyOfEmail(address)
                .flatMap(company -> scope.call(company, () -> accounts.byEmail(address)));
        boolean right = passwords.matches(password, found.map(Account::passwordHash).orElse(nobody));
        Account account = found.filter(Account::active)
                .orElseThrow(() -> refused("an unknown or switched-off account"));
        if (account.isLocked(clock.instant())) {
            throw refused("a locked account " + account.id());
        }
        if (!right) {
            countFailure(account);
            throw refused("a wrong password for " + account.id());
        }
        return account;
    }

    public void changePassword(Account account, String newPassword) {
        PasswordRules.check(newPassword);
        if (passwords.matches(newPassword, account.passwordHash())) {
            throw new AppException(HttpStatus.BAD_REQUEST, "Choose a different password.");
        }
        String hash = passwords.encode(newPassword);
        scope.run(account.companyId(), () -> {
            accounts.setPassword(account.id(), hash);
            history.add(account.companyId(), account.id(), "changed their password", account.email());
        });
    }

    /** For somebody who is signed in. A wrong password counts like one at the sign-in. */
    public void changeOwnPassword(UUID company, UUID id, String now, String wanted) {
        Account account = current(company, id)
                .orElseThrow(() -> new AppException(HttpStatus.UNAUTHORIZED, "Sign in again."));
        if (account.isLocked(clock.instant())) {
            throw new AppException(HttpStatus.CONFLICT, "Too many wrong tries. Try again in 15 minutes.");
        }
        if (!passwords.matches(now, account.passwordHash())) {
            countFailure(account);
            throw new AppException(HttpStatus.BAD_REQUEST, "This isn't your password.", "current");
        }
        PasswordRules.check(wanted, "password");
        if (now.equals(wanted)) {
            throw new AppException(HttpStatus.BAD_REQUEST, "Choose a different password.", "password");
        }
        String hash = passwords.encode(wanted);
        scope.run(company, () -> {
            accounts.replacePassword(id, hash);
            accounts.clearFailures(id);
            history.add(company, id, "changed their password", account.email());
        });
    }

    public void endSessions(UUID company, UUID id) {
        scope.run(company, () -> {
            Account account = accounts.byId(id).orElseThrow();
            accounts.endSessions(id);
            history.add(company, id, "signed out their other devices", account.email());
        });
    }

    /** A new key for an authenticator app. Nothing is saved until a code from it arrives. */
    public Setup newSecondFactor(Account account) {
        String secret = Totp.newSecret();
        String address = "otpauth://totp/%s:%s?secret=%s&issuer=%s"
                .formatted(product, account.email(), secret, product);
        return new Setup(secret, address);
    }

    /** Saves the new key once it has given a right code, and returns new recovery codes. */
    public List<String> confirmSecondFactor(Account account, String secret, String code) {
        // A new key has no used time step yet.
        long step = accept(account, secret, code, 0);
        List<String> codes = RecoveryCodes.fresh();
        scope.run(account.companyId(), () -> {
            accounts.setSecondFactorSecret(account.id(), cipher.lock(secret));
            accounts.acceptSecondFactor(account.id(), step);
            recoveryCodes.replace(account.companyId(), account.id(),
                    codes.stream().map(RecoveryCodes::hash).toList());
            history.add(account.companyId(), account.id(), "set up a second factor", account.email());
            history.add(account.companyId(), account.id(), "signed in", account.email());
        });
        return codes;
    }

    public void checkCode(Account account, String code) {
        if (account.secondFactorSecret() == null) {
            throw refused("a code for account " + account.id());
        }
        long step = accept(account, cipher.open(account.secondFactorSecret()), code,
                account.secondFactorLastStep());
        scope.run(account.companyId(), () -> {
            accounts.acceptSecondFactor(account.id(), step);
            history.add(account.companyId(), account.id(), "signed in", account.email());
        });
    }

    /** Uses up one recovery code. The person then sets up a new phone. */
    public void useRecoveryCode(Account account, String code) {
        refuseIfLocked(account);
        boolean right = scope.call(account.companyId(), () -> {
            boolean found = recoveryCodes.use(account.id(), RecoveryCodes.hash(code));
            if (found) {
                accounts.clearFailures(account.id());
                history.add(account.companyId(), account.id(), "used a recovery code", account.email());
            }
            return found;
        });
        if (!right) {
            countFailure(account);
            throw refused("a wrong recovery code for " + account.id());
        }
    }

    /** The account as it is now, or nothing when it was switched off in the meantime. */
    public Optional<Account> current(UUID company, UUID id) {
        return scope.call(company, () -> accounts.byId(id).filter(Account::active));
    }

    private long accept(Account account, String secret, String code, long lastStep) {
        refuseIfLocked(account);
        OptionalLong step = Totp.accept(secret, code, clock.instant(), lastStep);
        if (step.isEmpty()) {
            countFailure(account);
            throw refused("a wrong code for " + account.id());
        }
        return step.getAsLong();
    }

    private void refuseIfLocked(Account account) {
        if (account.isLocked(clock.instant())) {
            throw refused("a locked account " + account.id());
        }
    }

    private void countFailure(Account account) {
        int failures = account.failedSignIns() + 1;
        Instant until = failures >= TRIES ? clock.instant().plus(LOCKED_FOR) : null;
        // After a lock, counting starts again.
        scope.run(account.companyId(),
                () -> accounts.recordFailure(account.id(), until == null ? failures : 0, until));
    }

    private AppException refused(String what) {
        log.warn("Sign-in refused: {}", what);
        return new AppException(HttpStatus.UNAUTHORIZED, REFUSED);
    }
}
