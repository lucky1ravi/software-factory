package com.wissen.product.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnExpression;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.client.registration.ClientRegistration;
import org.springframework.security.oauth2.client.registration.ClientRegistrationRepository;
import org.springframework.security.oauth2.client.registration.ClientRegistrations;
import org.springframework.security.oauth2.client.registration.InMemoryClientRegistrationRepository;
import org.springframework.util.StringUtils;

/** The company's own login, when SSO_ISSUER is set. Half-set settings stop the start. */
@Configuration
@ConditionalOnExpression("'${product.sso.issuer:}' != ''")
public class CompanyLoginConfig {

    public static final String NAME = "company";

    @Bean
    public ClientRegistrationRepository companyLogin(ProductProperties settings,
            @Value("${server.servlet.session.cookie.same-site:}") String sameSite) {
        ProductProperties.Sso sso = settings.sso();
        require(StringUtils.hasText(sso.clientId()), "SSO_CLIENT_ID");
        require(StringUtils.hasText(sso.clientSecret()), "SSO_CLIENT_SECRET");
        require(StringUtils.hasText(sso.emailDomain()), "SSO_EMAIL_DOMAIN");
        require(StringUtils.hasText(settings.publicAddress()), "PUBLIC_ADDRESS");
        require(!"strict".equalsIgnoreCase(sameSite), "COOKIE_SAME_SITE=lax");
        ClientRegistration registration = ClientRegistrations.fromIssuerLocation(sso.issuer())
                .registrationId(NAME)
                .clientId(sso.clientId())
                .clientSecret(sso.clientSecret())
                .scope("openid", "email", "profile")
                .redirectUri(settings.publicAddress() + "/login/oauth2/code/" + NAME)
                .build();
        return new InMemoryClientRegistrationRepository(registration);
    }

    private static void require(boolean there, String setting) {
        if (!there) {
            throw new IllegalStateException("Company sign-in needs " + setting + ".");
        }
    }
}
