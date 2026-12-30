package com.wissen.product.account;

import com.wissen.product.account.AccountRepository.Line;
import com.wissen.product.account.AccountRepository.Order;
import com.wissen.product.account.AccountRepository.Wanted;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.notifications.Notifications;
import com.wissen.product.notifications.Notifications.News;
import com.wissen.product.web.AppException;
import com.wissen.product.web.ChangedMeanwhile;
import com.wissen.product.web.PageOf;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/** The users of one company, as its admins look after them. */
@Service
@RequiredArgsConstructor
public class TeamService {

    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final RecoveryCodeRepository recoveryCodes;
    private final History history;
    private final PasswordEncoder passwords;
    private final Notifications notifications;

    public List<Account> members(UUID company) {
        return scope.call(company, accounts::all);
    }

    public PageOf<Line> page(UUID company, Wanted wanted, int page, int size) {
        return scope.call(company, () -> {
            Wanted everyone = new Wanted("", List.of(), null, Order.NAME, false);
            long all = accounts.count(everyone);
            long active = accounts.count(new Wanted("", List.of(), true, Order.NAME, false));
            long found = accounts.count(wanted);
            int shown = PageOf.page(page, size, found);
            return new PageOf<>(accounts.page(wanted, shown, size), found, all, shown, size,
                    Map.of("all", all, "active", active, "off", all - active));
        });
    }

    /** Nobody changes their own role, and at least one admin always stays. */
    public Line change(UUID company, UUID actor, UUID user, String name, Role role, int version) {
        return scope.call(company, () -> {
            accounts.waitForOtherAdmins();
            Line before = accounts.line(user).orElseThrow(TeamService::nobody);
            if (actor.equals(user) && role != before.role()) {
                throw new AppException(HttpStatus.BAD_REQUEST, "Another admin has to change your own role.", "role");
            }
            if (!accounts.change(user, name.strip(), role, version)) {
                throw new ChangedMeanwhile(accounts.line(user).orElseThrow(TeamService::nobody));
            }
            anAdminStays();
            history.add(company, actor, "changed a user", what(before, name.strip(), role));
            if (!actor.equals(user) && role != before.role()) {
                tell(company, actor, user, " changed your role to " + role.words(), "");
            }
            return accounts.line(user).orElseThrow(TeamService::nobody);
        });
    }

    private static String what(Line before, String name, Role role) {
        StringBuilder text = new StringBuilder(before.email());
        if (!before.name().equals(name)) {
            text.append(", name: ").append(before.name()).append(" → ").append(name);
        }
        if (before.role() != role) {
            text.append(", role: ").append(before.role().words()).append(" → ").append(role.words());
        }
        return text.toString();
    }

    private void tell(UUID company, UUID actor, UUID user, String what, String more) {
        notifications.tell(company, user, new News("account", nameOf(actor) + what, more, "/profile"));
    }

    private void tellAdmins(UUID company, UUID actor, UUID about, String what, String email) {
        String link = "/team?search=" + URLEncoder.encode(email, StandardCharsets.UTF_8);
        notifications.tellOtherAdmins(company, actor, about, new News("team", nameOf(actor) + what, email, link));
    }

    private String nameOf(UUID actor) {
        return accounts.line(actor).map(Line::name).orElse("An admin");
    }

    private void anAdminStays() {
        if (accounts.admins() == 0) {
            throw new AppException(HttpStatus.CONFLICT, "At least one admin has to stay.");
        }
    }

    private static AppException nobody() {
        return new AppException(HttpStatus.NOT_FOUND, "There is no such user.");
    }

    public UUID add(UUID company, UUID actor, String email, String name, Role role, String temporary) {
        PasswordRules.check(temporary, "temporaryPassword");
        UUID id = UUID.randomUUID();
        String address = email.strip().toLowerCase(Locale.ROOT);
        String hash = passwords.encode(temporary);
        try {
            scope.run(company, () -> {
                accounts.add(id, company, address, name.strip(), role, hash);
                history.add(company, actor, "added a user", address + " as " + role.words());
                tellAdmins(company, actor, id, " added " + name.strip() + " to the team", address);
            });
        } catch (DuplicateKeyException duplicate) {
            throw new AppException(HttpStatus.CONFLICT, "This email address is taken.", "email");
        }
        return id;
    }

    /** For a forgotten password or a lost phone without recovery codes. */
    public void resetSignIn(UUID company, UUID actor, UUID user, String temporary) {
        if (actor.equals(user)) {
            throw new AppException(HttpStatus.BAD_REQUEST,
                    "Another admin has to reset your own sign-in.");
        }
        PasswordRules.check(temporary, "temporaryPassword");
        String hash = passwords.encode(temporary);
        scope.run(company, () -> {
            Account account = accounts.byId(user).orElseThrow(
                    () -> new AppException(HttpStatus.NOT_FOUND, "There is no such user."));
            accounts.resetSignIn(user, hash);
            recoveryCodes.removeAll(user);
            history.add(company, actor, "reset a user's sign-in", account.email());
            tell(company, actor, user, " reset your sign-in",
                    "If you didn't ask for this, tell an admin of your company.");
        });
    }

    public void deactivate(UUID company, UUID actor, UUID user) {
        if (actor.equals(user)) {
            throw new AppException(HttpStatus.BAD_REQUEST, "You can't switch off your own account.");
        }
        scope.run(company, () -> {
            accounts.waitForOtherAdmins();
            Line person = accounts.line(user).orElseThrow(TeamService::nobody);
            // A second click, or another admin at the same moment: it's already as wanted.
            if (person.active()) {
                accounts.setActive(user, false);
                anAdminStays();
                history.add(company, actor, "switched off a user", person.email());
                tellAdmins(company, actor, user, " switched off " + person.name(), person.email());
            }
        });
    }

    public void activate(UUID company, UUID actor, UUID user) {
        scope.run(company, () -> {
            accounts.waitForOtherAdmins();
            Line person = accounts.line(user).orElseThrow(TeamService::nobody);
            if (!person.active()) {
                accounts.setActive(user, true);
                history.add(company, actor, "switched a user on again", person.email());
            }
        });
    }
}
