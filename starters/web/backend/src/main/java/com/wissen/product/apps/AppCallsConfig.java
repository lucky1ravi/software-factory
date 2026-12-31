package com.wissen.product.apps;

import com.wissen.product.account.AccountRepository;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.data.CompanyScope;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.intercept.AuthorizationFilter;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;

/**
 * Calls from other apps, all under /api/apps/. They come with a key and no session, and
 * can reach nothing else. People can't reach these addresses with their sign-in.
 */
@Configuration
@EnableConfigurationProperties(AppLinks.class)
public class AppCallsConfig {

    private static final String CALLS = "/api/apps/**";

    @Bean
    @Order(1)
    SecurityFilterChain appCalls(HttpSecurity http, AppLinks links, ProductProperties settings,
            CompanyScope scope, AccountRepository accounts) throws Exception {
        AppKeyFilter key = new AppKeyFilter(links, settings.firstAdminEmail(), scope, accounts);
        http
                .securityMatcher(CALLS)
                // No session and no cookie, so another site has nothing to forge with.
                .csrf(csrf -> csrf.ignoringRequestMatchers(CALLS))
                .sessionManagement(sessions -> sessions
                        .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .requestCache(cache -> cache.disable())
                .authorizeHttpRequests(requests -> requests.anyRequest().hasRole("APP"))
                .exceptionHandling(errors -> errors
                        .authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
                .addFilterBefore(key, AuthorizationFilter.class);
        return http.build();
    }
}
