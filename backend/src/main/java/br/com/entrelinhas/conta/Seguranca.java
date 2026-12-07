package br.com.entrelinhas.conta;

import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.DispatcherType;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.crypto.password.Pbkdf2PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.servlet.util.matcher.PathPatternRequestMatcher;

@Configuration
class Seguranca {
    @Bean
    PasswordEncoder passwordEncoder() {
        return Pbkdf2PasswordEncoder.defaultsForSpringSecurity_v5_8();
    }

    @Bean
    SecurityFilterChain filtro(HttpSecurity http) throws Exception {
        return http
                .requestCache(cache -> cache.disable())
                .authorizeHttpRequests(acesso -> acesso
                        .dispatcherTypeMatchers(DispatcherType.ERROR).permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/status", "/api/v1/csrf").permitAll()
                        .requestMatchers(HttpMethod.POST, "/api/v1/contas", "/api/v1/sessao").permitAll()
                        .anyRequest().authenticated())
                .exceptionHandling(erros -> erros
                        .authenticationEntryPoint((pedido, resposta, falha) ->
                                resposta.setStatus(HttpServletResponse.SC_UNAUTHORIZED))
                        .accessDeniedHandler((pedido, resposta, falha) ->
                                resposta.setStatus(HttpServletResponse.SC_FORBIDDEN)))
                .formLogin(login -> login
                        .loginPage("/")
                        .loginProcessingUrl("/api/v1/sessao")
                        .usernameParameter("email")
                        .passwordParameter("senha")
                        .successHandler((pedido, resposta, conta) -> resposta.setStatus(HttpServletResponse.SC_NO_CONTENT))
                        .failureHandler((pedido, resposta, falha) -> resposta.setStatus(HttpServletResponse.SC_UNAUTHORIZED)))
                .logout(saida -> saida
                        .logoutRequestMatcher(PathPatternRequestMatcher.withDefaults().matcher(HttpMethod.DELETE, "/api/v1/sessao"))
                        .deleteCookies("JSESSIONID")
                        .logoutSuccessHandler((pedido, resposta, conta) -> resposta.setStatus(HttpServletResponse.SC_NO_CONTENT)))
                .build();
    }
}
