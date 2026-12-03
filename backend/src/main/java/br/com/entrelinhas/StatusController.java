package br.com.entrelinhas;

import org.springframework.dao.DataAccessException;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StatusController {
    private final JdbcClient jdbc;

    public StatusController(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/api/status")
    public ResponseEntity<Status> status() {
        try {
            jdbc.sql("SELECT 1").query(Integer.class).single();
            return ResponseEntity.ok(new Status("disponivel", "disponivel"));
        } catch (DataAccessException exception) {
            return ResponseEntity.status(503).body(new Status("disponivel", "indisponivel"));
        }
    }

    public record Status(String api, String banco) {}
}
