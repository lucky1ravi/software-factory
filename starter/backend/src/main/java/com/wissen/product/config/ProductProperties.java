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
        String firstAdminPassword) {
}
