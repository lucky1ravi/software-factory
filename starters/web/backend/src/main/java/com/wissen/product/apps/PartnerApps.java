package com.wissen.product.apps;

import java.time.Duration;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** Calls to the other apps. Use this for every one, so that the key goes only to its app. */
@Component
@RequiredArgsConstructor
public class PartnerApps {

    private static final Duration WAIT = Duration.ofSeconds(10);

    private final AppLinks links;

    /** Ready to call the partner: {@code client("orders").get().uri("/api/apps/...")}. */
    public RestClient client(String name) {
        AppLinks.Partner partner = links.partners().get(name);
        if (partner == null) {
            throw new IllegalStateException("No partner app is set up with the name " + name + ".");
        }
        SimpleClientHttpRequestFactory requests = new SimpleClientHttpRequestFactory();
        requests.setConnectTimeout(WAIT);
        requests.setReadTimeout(WAIT);
        return RestClient.builder()
                .requestFactory(requests)
                .baseUrl(partner.url())
                .defaultHeader(HttpHeaders.AUTHORIZATION, "Bearer " + partner.key())
                .build();
    }
}
