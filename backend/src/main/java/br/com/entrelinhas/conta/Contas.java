package br.com.entrelinhas.conta;

import java.util.Locale;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
class Contas implements UserDetailsService {
    private final JdbcClient jdbc;
    private final PasswordEncoder senhas;

    Contas(JdbcClient jdbc, PasswordEncoder senhas) {
        this.jdbc = jdbc;
        this.senhas = senhas;
    }

    static String normalizarEmail(String email) {
        return email.strip().toLowerCase(Locale.ROOT);
    }

    void cadastrar(String email, String senha) {
        jdbc.sql("""
                INSERT INTO conta (email, senha_hash) VALUES (:email, :hash)
                ON CONFLICT (email) DO NOTHING
                """)
                .param("email", email)
                .param("hash", senhas.encode(senha))
                .update();
    }

    @Override
    public UserDetails loadUserByUsername(String email) {
        return jdbc.sql("SELECT email, senha_hash FROM conta WHERE email = :email")
                .param("email", normalizarEmail(email))
                .query((linha, numero) -> User.withUsername(linha.getString("email"))
                        .password(linha.getString("senha_hash"))
                        .roles("USUARIO")
                        .build())
                .optional()
                .orElseThrow(() -> new UsernameNotFoundException("Credenciais inválidas."));
    }
}
