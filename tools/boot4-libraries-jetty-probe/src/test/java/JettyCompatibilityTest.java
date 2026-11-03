import com.github.tomakehurst.wiremock.WireMockServer;
import org.junit.jupiter.api.Test;

import java.net.URI;

import static com.github.tomakehurst.wiremock.client.WireMock.*;
import static com.github.tomakehurst.wiremock.core.WireMockConfiguration.options;
import static org.junit.jupiter.api.Assertions.assertEquals;

class JettyCompatibilityTest {
    @Test
    void servesRequests() throws Exception {
        WireMockServer server = new WireMockServer(options().dynamicPort());
        try {
            server.start();
            server.stubFor(get(urlEqualTo("/audit")).willReturn(ok("boot4")));
            try (var stream = URI.create(server.baseUrl() + "/audit").toURL().openStream()) {
                assertEquals("boot4", new String(stream.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8));
            }
        } finally {
            server.stop();
        }
    }
}
