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
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Predicate;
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

    private enum Tried {
        RIGHT,
        WRONG,
        LOCKED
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
        refuseUnless(account, "a wrong password", held -> right);
        return account;
    }

    /** Returns the account as it is afterwards. Whoever else began to sign in starts again. */
    public Account changePassword(Account account, String newPassword) {
        PasswordRules.check(newPassword);
        if (passwords.matches(newPassword, account.passwordHash())) {
            throw new AppException(HttpStatus.BAD_REQUEST, "Choose a different password.");
        }
        String hash = passwords.encode(newPassword);
        return scope.call(account.companyId(), () -> {
            hold(account);
            accounts.replacePassword(account.id(), hash);
            history.add(account.companyId(), account.id(), "changed their password", account.email());
            return accounts.byId(account.id()).orElseThrow();
        });
    }

    /** For somebody who is signed in. A wrong password counts like one at the sign-in. */
    public void changeOwnPassword(UUID company, UUID id, String now, String wanted) {
        Account account = current(company, id)
                .orElseThrow(() -> new AppException(HttpStatus.UNAUTHORIZED, "Sign in again."));
        boolean right = passwords.matches(now, account.passwordHash());
        Tried tried = judge(account, held -> right);
        if (tried == Tried.LOCKED) {
            throw new AppException(HttpStatus.CONFLICT, "Too many wrong tries. Try again in 15 minutes.");
        }
        if (tried == Tried.WRONG) {
            throw new AppException(HttpStatus.BAD_REQUEST, "This isn't your password.", "current");
        }
        PasswordRules.check(wanted, "password");
        if (now.equals(wanted)) {
            throw new AppException(HttpStatus.BAD_REQUEST, "Choose a different password.", "password");
        }
        String hash = passwords.encode(wanted);
        scope.run(company, () -> {
            hold(account);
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

    /**
     * Saves the new key once it has given a right code, together with new recovery codes.
     * Returns the account as it is afterwards: whoever is signed in elsewhere is out.
     */
    public Account confirmSecondFactor(Account account, String secret, String code, List<String> newCodes) {
        AtomicReference<Account> ready = new AtomicReference<>();
        refuseUnless(account, "a wrong code", held -> {
            // A new key has no used time step yet.
            OptionalLong step = Totp.accept(secret, code, clock.instant(), 0);
            step.ifPresent(used -> {
                accounts.setSecondFactorSecret(held.id(), cipher.lock(secret));
                accounts.acceptSecondFactor(held.id(), used);
                recoveryCodes.replace(held.companyId(), held.id(),
                        newCodes.stream().map(RecoveryCodes::hash).toList());
                history.add(held.companyId(), held.id(), "set up a second factor", held.email());
                history.add(held.companyId(), held.id(), "signed in", held.email());
                ready.set(accounts.byId(held.id()).orElseThrow());
            });
            return step.isPresent();
        });
        return ready.get();
    }

    public void checkCode(Account account, String code) {
        refuseUnless(account, "a wrong code", held -> {
            OptionalLong step = held.secondFactorSecret() == null
                    ? OptionalLong.empty()
                    : Totp.accept(cipher.open(held.secondFactorSecret()), code, clock.instant(),
                            held.secondFactorLastStep());
            step.ifPresent(used -> {
                accounts.acceptSecondFactor(held.id(), used);
                history.add(held.companyId(), held.id(), "signed in", held.email());
            });
            return step.isPresent();
        });
    }

    /** Uses up one recovery code. The person then sets up a new phone. */
    public void useRecoveryCode(Account account, String code) {
        refuseUnless(account, "a wrong recovery code", held -> {
            boolean found = recoveryCodes.use(held.id(), RecoveryCodes.hash(code));
            if (found) {
                accounts.clearFailures(held.id());
                history.add(held.companyId(), held.id(), "used a recovery code", held.email());
            }
            return found;
        });
    }

    /** The account as it is now, or nothing when it was switched off in the meantime. */
    public Optional<Account> current(UUID company, UUID id) {
        return scope.call(company, () -> accounts.byId(id).filter(Account::active));
    }

    private void refuseUnless(Account account, String wrong, Predicate<Account> right) {
        switch (judge(account, right)) {
            case LOCKED -> throw refused("a locked account " + account.id());
            case WRONG -> throw refused(wrong + " for " + account.id());
            case RIGHT -> {
            }
        }
    }

    /**
     * Judges one try, and counts it when it's wrong. Tries for the same account wait here for
     * each other: a hundred at the same moment are a hundred, not one. So `right` has to be
     * quick, and gets the account as it is after the try before. Compare a password earlier.
     */
    private Tried judge(Account account, Predicate<Account> right) {
        return scope.call(account.companyId(), () -> {
            Account held = hold(account);
            if (held.isLocked(clock.instant())) {
                return Tried.LOCKED;
            }
            if (right.test(held)) {
                return Tried.RIGHT;
            }
            boolean enough = held.failedSignIns() + 1 >= TRIES;
            // After a lock, counting starts again.
            accounts.recordFailure(held.id(), enough ? 0 : held.failedSignIns() + 1,
                    enough ? clock.instant().plus(LOCKED_FOR) : null);
            return Tried.WRONG;
        });
    }

    /** What somebody began before a reset, a new password or a new phone ends here. */
    private Account hold(Account seen) {
        return accounts.hold(seen.id())
                .filter(now -> now.active() && now.signInResets() == seen.signInResets())
                .orElseThrow(() -> refused("a step from before a reset of " + seen.id()));
    }

    private AppException refused(String what) {
        log.warn("Sign-in refused: {}", what);
        return new AppException(HttpStatus.UNAUTHORIZED, REFUSED);
    }
}
