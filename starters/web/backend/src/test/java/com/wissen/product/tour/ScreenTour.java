package com.wissen.product.tour;

import static org.assertj.core.api.Assertions.assertThat;

import com.wissen.product.support.ApiTest;
import java.io.IOException;
import java.nio.file.Path;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/**
 * Starts the app with a throwaway database and photographs its screens (e2e/tour.mjs), so
 * that a person can see a change before approving it. It is not one of the tests: its name
 * doesn't end in Test. Build the screens first, then:
 * SCREENS_DIR=/tmp/screens mvn -f backend/pom.xml test -Dtest=com.wissen.product.tour.ScreenTour
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class ScreenTour extends ApiTest {

    @LocalServerPort
    private int port;

    @DynamicPropertySource
    static void screens(DynamicPropertyRegistry settings) {
        settings.add("spring.web.resources.static-locations", () -> "file:../frontend/dist/");
        settings.add("server.servlet.session.cookie.secure", () -> "false");
    }

    @Test
    void photographsEveryScreen() throws IOException, InterruptedException {
        ProcessBuilder node = new ProcessBuilder("node", "tour.mjs")
                .directory(Path.of("..", "e2e").toFile())
                .inheritIO();
        node.environment().put("BASE_URL", "http://localhost:" + port);
        node.environment().put("E2E_EMAIL", email(company("Example company")));
        node.environment().put("E2E_PASSWORD", PASSWORD);

        Process tour = node.start();

        assertThat(tour.waitFor(19, TimeUnit.MINUTES)).as("the tour ended").isTrue();
        assertThat(tour.exitValue()).isZero();
    }
}
