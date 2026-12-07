package br.com.entrelinhas;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = "spring.flyway.enabled=false")
class EntrelinhasApplicationTests {
	@LocalServerPort
	int porta;

	@Test
	void contaPrivadaExigeSessao() throws Exception {
		var pedido = HttpRequest.newBuilder(url("/api/v1/conta")).GET().build();
		var resposta = HttpClient.newHttpClient().send(pedido, HttpResponse.BodyHandlers.discarding());
		assertEquals(401, resposta.statusCode());
	}

	@Test
	void cadastroSemCsrfRetorna403() throws Exception {
		var pedido = HttpRequest.newBuilder(url("/api/v1/contas"))
				.header("Content-Type", "application/json")
				.POST(HttpRequest.BodyPublishers.ofString("{}"))
				.build();
		var resposta = HttpClient.newHttpClient().send(pedido, HttpResponse.BodyHandlers.discarding());
		assertEquals(403, resposta.statusCode());
	}

	private URI url(String caminho) {
		return URI.create("http://127.0.0.1:" + porta + caminho);
	}
}
