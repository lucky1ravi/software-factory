package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.PasswordRules;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.web.AppException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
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
 * code from an authenticator app. Too many wrong tries lock the account for a while.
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
    private final History history;
    private final PasswordEncoder passwords;
    private final SecretCipher cipher;
    private final Clock clock = Clock.systemUTC();
    // What the authenticator app shows next to the code.
    private final String product;
    // Checked for unknown addresses too, so that the time taken tells nothing.
    private final String nobody;

    public SignInService(CompanyScope scope, AccountRepository accounts, History history,
            PasswordEncoder passwords, SecretCipher cipher,
            @Value("${spring.application.name}") String product) {
        this.scope = scope;
        this.accounts = accounts;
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

    public Setup startSecondFactor(Account account) {
        String secret = Totp.newSecret();
        scope.run(account.companyId(),
                () -> accounts.setSecondFactorSecret(account.id(), cipher.lock(secret)));
        String address = "otpauth://totp/%s:%s?secret=%s&issuer=%s"
                .formatted(product, account.email(), secret, product);
        return new Setup(secret, address);
    }

    public void checkCode(Account account, String code) {
        if (account.isLocked(clock.instant()) || account.secondFactorSecret() == null) {
            throw refused("a code for account " + account.id());
        }
        OptionalLong step = Totp.accept(cipher.open(account.secondFactorSecret()), code,
                clock.instant(), account.secondFactorLastStep());
        if (step.isEmpty()) {
            countFailure(account);
            throw refused("a wrong code for " + account.id());
        }
        scope.run(account.companyId(), () -> {
            accounts.acceptSecondFactor(account.id(), step.getAsLong());
            history.add(account.companyId(), account.id(), "signed in", account.email());
        });
    }

    /** The account as it is now, or nothing when it was switched off in the meantime. */
    public Optional<Account> current(UUID company, UUID id) {
        return scope.call(company, () -> accounts.byId(id).filter(Account::active));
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
