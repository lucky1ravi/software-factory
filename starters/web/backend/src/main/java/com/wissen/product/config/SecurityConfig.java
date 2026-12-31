package com.wissen.product.config;

import com.wissen.product.auth.ActiveAccountFilter;
import com.wissen.product.auth.CompanySignIn;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.client.registration.ClientRegistrationRepository;
import org.springframework.security.oauth2.client.web.DefaultOAuth2AuthorizationRequestResolver;
import org.springframework.security.oauth2.client.web.OAuth2AuthorizationRequestCustomizers;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.authentication.SimpleUrlAuthenticationFailureHandler;
import org.springframework.security.web.authentication.logout.HttpStatusReturningLogoutSuccessHandler;
import org.springframework.security.web.context.NullSecurityContextRepository;
import org.springframework.security.web.context.SecurityContextHolderFilter;
import org.springframework.security.web.header.writers.ReferrerPolicyHeaderWriter.ReferrerPolicy;

/** Who may call what. Anything that isn't named here is refused. */
@Configuration
public class SecurityConfig {

    private static final String PAGE_RULES =
            "default-src 'self'; img-src 'self' data:; object-src 'none'; "
                    + "frame-ancestors 'none'; base-uri 'self'; form-action 'self'";

    @Bean
    SecurityFilterChain api(HttpSecurity http, ActiveAccountFilter activeAccount,
            ObjectProvider<ClientRegistrationRepository> companyLogin, CompanySignIn companySignIn)
            throws Exception {
        ClientRegistrationRepository logins = companyLogin.getIfAvailable();
        if (logins != null) {
            companyLogin(http, logins, companySignIn);
        }
        http
                .csrf(csrf -> csrf.spa())
                .authorizeHttpRequests(requests -> requests
                        .requestMatchers("/api/sign-in/**").permitAll()
                        .requestMatchers("/api/team/**", "/api/history/**").hasRole("ADMIN")
                        // Only this product's own sign-in gives these roles.
                        .requestMatchers("/api/**").hasAnyRole("ADMIN", "MEMBER")
                        .requestMatchers("/actuator/health/**").permitAll()
                        .requestMatchers("/", "/index.html", "/assets/**", "/favicon.svg").permitAll()
                        .anyRequest().denyAll())
                .exceptionHandling(errors -> errors
                        .authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
                .headers(headers -> headers
                        .contentSecurityPolicy(policy -> policy.policyDirectives(PAGE_RULES))
                        .referrerPolicy(referrer -> referrer.policy(ReferrerPolicy.NO_REFERRER)))
                .logout(logout -> logout
                        .logoutUrl("/api/sign-out")
                        .logoutSuccessHandler(new HttpStatusReturningLogoutSuccessHandler()))
                .addFilterAfter(activeAccount, SecurityContextHolderFilter.class);
        return http.build();
    }

    private static void companyLogin(HttpSecurity http, ClientRegistrationRepository logins,
            CompanySignIn companySignIn) throws Exception {
        DefaultOAuth2AuthorizationRequestResolver requests = new DefaultOAuth2AuthorizationRequestResolver(
                logins, "/oauth2/authorization");
        requests.setAuthorizationRequestCustomizer(OAuth2AuthorizationRequestCustomizers.withPkce());
        http.oauth2Login(login -> login
                .clientRegistrationRepository(logins)
                .authorizationEndpoint(endpoint -> endpoint.authorizationRequestResolver(requests))
                // The other login's answer is never kept as a session: CompanySignIn decides.
                .securityContextRepository(new NullSecurityContextRepository())
                .successHandler(companySignIn)
                .failureHandler(new SimpleUrlAuthenticationFailureHandler(CompanySignIn.FAILED)));
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder(12);
    }

    /** Signing in is done by SignInService. This stops Spring from making a default user. */
    @Bean
    UserDetailsService noDefaultUser() {
        return new InMemoryUserDetailsManager();
    }
}
