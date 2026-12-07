package br.com.entrelinhas.conta;

import java.security.Principal;
import java.util.regex.Pattern;
import org.springframework.http.ResponseEntity;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
class ContaController {
    private static final Pattern EMAIL = Pattern.compile("[^\\s@]+@[^\\s@]+\\.[^\\s@]+");
    private final Contas contas;

    ContaController(Contas contas) {
        this.contas = contas;
    }

    @GetMapping("/api/v1/csrf")
    TokenCsrf csrf(CsrfToken token) {
        return new TokenCsrf(token.getHeaderName(), token.getToken());
    }

    @PostMapping("/api/v1/contas")
    ResponseEntity<?> cadastrar(@RequestBody Cadastro dados) {
        String email = dados.email() == null ? "" : Contas.normalizarEmail(dados.email());
        if (email.length() > 254 || !EMAIL.matcher(email).matches()
                || dados.senha() == null || dados.senha().length() < 12 || dados.senha().length() > 128) {
            return ResponseEntity.status(422)
                    .body(new Erro("Informe um e-mail válido e uma senha de 12 a 128 caracteres."));
        }
        contas.cadastrar(email, dados.senha());
        return ResponseEntity.accepted().build();
    }

    @GetMapping("/api/v1/conta")
    ContaAtual conta(Principal usuario) {
        return new ContaAtual(usuario.getName());
    }

    record Cadastro(String email, String senha) {}
    record TokenCsrf(String cabecalho, String token) {}
    record ContaAtual(String email) {}
    record Erro(String mensagem) {}
}
