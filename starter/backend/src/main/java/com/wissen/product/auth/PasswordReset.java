package com.wissen.product.auth;

import com.wissen.product.account.Account;
import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.PasswordResetRepository;
import com.wissen.product.account.PasswordRules;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.web.AppException;
import jakarta.annotation.PreDestroy;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.http.HttpStatus;
import org.springframework.mail.MailException;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

/**
 * A forgotten password: a link by email, good once and for half an hour. The second
 * factor is still asked for afterwards, so the mailbox alone opens nothing.
 */
@Slf4j
@Service
public class PasswordReset {

    private static final Duration GOOD_FOR = Duration.ofMinutes(30);
    // Stops someone from filling a person's mailbox.
    private static final Duration BETWEEN_MAILS = Duration.ofMinutes(5);
    private static final int WAITING = 100;

    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final PasswordResetRepository resets;
    private final History history;
    private final PasswordEncoder passwords;
    private final ProductProperties settings;
    private final JavaMailSender mail;
    private final SecureRandom random = new SecureRandom();
    // Done aside, so that the time taken doesn't tell whether an address is known.
    private final ExecutorService aside = new ThreadPoolExecutor(1, 1, 0, TimeUnit.SECONDS,
            new ArrayBlockingQueue<>(WAITING), new ThreadPoolExecutor.DiscardPolicy());

    public PasswordReset(CompanyScope scope, AccountRepository accounts, PasswordResetRepository resets,
            History history, PasswordEncoder passwords, ProductProperties settings,
            ObjectProvider<JavaMailSender> mail) {
        this.scope = scope;
        this.accounts = accounts;
        this.resets = resets;
        this.history = history;
        this.passwords = passwords;
        this.settings = settings;
        this.mail = mail.getIfAvailable();
    }

    public boolean isSetUp() {
        return mail != null && StringUtils.hasText(settings.mailFrom())
                && StringUtils.hasText(settings.publicAddress());
    }

    /** Says nothing about whether the address belongs to anyone. */
    public void ask(String email) {
        requireSetUp();
        String address = email.strip().toLowerCase(Locale.ROOT);
        aside.execute(() -> accounts.companyOfEmail(address)
                .flatMap(company -> scope.call(company, () -> accounts.byEmail(address)))
                .filter(Account::active)
                .ifPresent(this::sendLink));
    }

    public void use(String token, String newPassword) {
        requireSetUp();
        PasswordRules.check(newPassword);
        String hash = hash(token);
        UUID company = resets.companyOfReset(hash).orElseThrow(PasswordReset::tooOld);
        String password = passwords.encode(newPassword);
        scope.run(company, () -> {
            UUID user = resets.take(hash, Instant.now()).orElseThrow(PasswordReset::tooOld);
            Account account = accounts.byId(user).filter(Account::active)
                    .orElseThrow(PasswordReset::tooOld);
            accounts.replaceForgottenPassword(account.id(), password);
            history.add(company, account.id(), "set a new password from an email link", account.email());
        });
    }

    private void sendLink(Account account) {
        byte[] bytes = new byte[32];
        random.nextBytes(bytes);
        String token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        boolean send = scope.call(account.companyId(), () -> {
            if (resets.askedSince(account.id(), Instant.now().minus(BETWEEN_MAILS))) {
                return false;
            }
            resets.deleteFor(account.id());
            resets.add(account.companyId(), account.id(), hash(token), Instant.now().plus(GOOD_FOR));
            history.add(account.companyId(), account.id(), "asked for a password link", account.email());
            return true;
        });
        if (!send) {
            return;
        }
        SimpleMailMessage message = new SimpleMailMessage();
        message.setFrom(settings.mailFrom());
        message.setTo(account.email());
        message.setSubject("Choose a new password");
        // After "#", the secret never reaches the server's logs.
        message.setText("""
                Open this link to choose a new password. It works once, for 30 minutes.

                %s/#reset=%s

                If you didn't ask for it, do nothing: your password stays as it is.
                """.formatted(settings.publicAddress(), token));
        try {
            mail.send(message);
        } catch (MailException problem) {
            log.error("A password link couldn't be sent to account {}", account.id(), problem);
        }
    }

    private void requireSetUp() {
        if (!isSetUp()) {
            throw new AppException(HttpStatus.NOT_FOUND, "Passwords can't be reset by email here.");
        }
    }

    private static AppException tooOld() {
        return new AppException(HttpStatus.BAD_REQUEST, "This link doesn't work any more. Ask for a new one.");
    }

    private static String hash(String token) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(token.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException("This Java has no SHA-256.", impossible);
        }
    }

    @PreDestroy
    void stop() {
        aside.shutdown();
    }
}
