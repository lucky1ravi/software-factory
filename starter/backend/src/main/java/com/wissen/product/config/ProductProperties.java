package com.wissen.product.config;

import jakarta.validation.constraints.NotBlank;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@Validated
@ConfigurationProperties("product")
public record ProductProperties(
        @NotBlank String secretKey,
        String firstCompany,
        String firstAdminEmail,
        String firstAdminPassword,
        String publicAddress,
        String mailFrom,
        Sso sso) {

    public ProductProperties {
        // Paths are added to it.
        publicAddress = publicAddress == null ? "" : publicAddress.replaceAll("/+$", "");
    }

    public record Sso(String issuer, String clientId, String clientSecret, String emailDomain,
            boolean trustEmail, boolean trustSecondFactor) {
    }
}
