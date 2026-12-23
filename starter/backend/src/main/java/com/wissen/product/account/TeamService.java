package com.wissen.product.account;

import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.web.AppException;
import java.util.List;
import java.util.Locale;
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

    public List<Account> members(UUID company) {
        return scope.call(company, accounts::all);
    }

    public UUID add(UUID company, UUID actor, String email, String name, Role role, String temporary) {
        PasswordRules.check(temporary);
        UUID id = UUID.randomUUID();
        String address = email.strip().toLowerCase(Locale.ROOT);
        String hash = passwords.encode(temporary);
        try {
            scope.run(company, () -> {
                accounts.add(id, company, address, name.strip(), role, hash);
                history.add(company, actor, "added a user", address + " as " + role);
            });
        } catch (DuplicateKeyException duplicate) {
            throw new AppException(HttpStatus.CONFLICT, "This email address is taken.");
        }
        return id;
    }

    /** For a forgotten password or a lost phone without recovery codes. */
    public void resetSignIn(UUID company, UUID actor, UUID user, String temporary) {
        if (actor.equals(user)) {
            throw new AppException(HttpStatus.BAD_REQUEST,
                    "Another admin has to reset your own sign-in.");
        }
        PasswordRules.check(temporary);
        String hash = passwords.encode(temporary);
        scope.run(company, () -> {
            Account account = accounts.byId(user).orElseThrow(
                    () -> new AppException(HttpStatus.NOT_FOUND, "There is no such user."));
            accounts.resetSignIn(user, hash);
            recoveryCodes.removeAll(user);
            history.add(company, actor, "reset a user's sign-in", account.email());
        });
    }

    public void deactivate(UUID company, UUID actor, UUID user) {
        if (actor.equals(user)) {
            throw new AppException(HttpStatus.BAD_REQUEST, "You can't switch off your own account.");
        }
        scope.run(company, () -> {
            Account account = accounts.byId(user).orElseThrow(
                    () -> new AppException(HttpStatus.NOT_FOUND, "There is no such user."));
            accounts.deactivate(user);
            history.add(company, actor, "switched off a user", account.email());
        });
    }
}
