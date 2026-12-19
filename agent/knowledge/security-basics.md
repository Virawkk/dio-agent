# Fundamentos de Segurança

Conhecimento de base que o DIO Agent usa ao conduzir a skill de Análise de Vulnerabilidades.

## Conceitos-chave

**Vulnerabilidade:** uma falha ou fraqueza em um sistema, código ou configuração que pode ser explorada para comprometer sua segurança. Exemplo: um formulário de upload que aceita qualquer tipo de arquivo sem validação.

**Ameaça:** qualquer coisa com potencial de explorar uma vulnerabilidade — pode ser uma pessoa (atacante), um software (malware) ou um evento (falha de hardware).

**Risco:** a combinação entre a probabilidade de uma ameaça explorar uma vulnerabilidade e o impacto que isso causaria. Risco = Impacto × Probabilidade.

## A Tríade CIA (Confidencialidade, Integridade, Disponibilidade)

- **Confidencialidade:** garantir que a informação só seja acessada por quem tem permissão. Quebrada, por exemplo, quando um keylogger captura senhas digitadas.
- **Integridade:** garantir que a informação não seja alterada indevidamente. Quebrada, por exemplo, quando um ransomware criptografa arquivos sem autorização.
- **Disponibilidade:** garantir que sistemas e dados estejam acessíveis quando necessário. Quebrada, por exemplo, em um ataque de negação de serviço (DoS) ou quando um ransomware torna arquivos inacessíveis.

## Boas práticas relacionadas a manipulação de arquivos

- Nunca confiar no nome, extensão ou conteúdo declarado de um arquivo enviado pelo usuário — validar o conteúdo real.
- Nunca construir caminhos de arquivo concatenando entrada do usuário diretamente (abre brecha para Path Traversal, ex.: `../../etc/passwd`).
- Limitar permissões de escrita/execução ao mínimo necessário (princípio do menor privilégio).
- Nunca desserializar dados de origem não confiável sem validação — pode levar à execução remota de código.
- Manter backups regulares e offline como defesa contra ataques de integridade (ex.: ransomware).

## CWEs comuns (referenciadas pela skill de Análise de Vulnerabilidades)

| CWE | Nome | Relacionado a |
|---|---|---|
| CWE-89 | SQL Injection | Entrada não sanitizada em consultas |
| CWE-22 | Path Traversal | Manipulação insegura de caminhos de arquivo |
| CWE-434 | Upload de arquivo sem restrição | Validação ausente em uploads |
| CWE-502 | Desserialização insegura | Execução de código via dados não confiáveis |
| CWE-256 | Armazenamento de senha em texto plano | Ausência de hash/salt |