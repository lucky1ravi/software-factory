package com.wissen.product.auth;

import com.wissen.product.account.Role;
import java.io.Serializable;
import java.security.Principal;
import java.util.UUID;

/** Who is signed in. Controllers get it with @AuthenticationPrincipal. */
public record SignedInUser(UUID id, UUID companyId, Role role) implements Principal, Serializable {

    @Override
    public String getName() {
        return id.toString();
    }
}
