# Análise de Segurança (AppSec) — `app.py`

Este documento resume a revisão de segurança do arquivo [`app.py`](./app.py), explicando a falha principal, como ela pode ser explorada de forma conceitual, o mapeamento no MITRE ATT&CK, pontos adicionais de atenção e uma versão reescrita de forma segura.

---

## 1. Falha principal: SQL Injection (CWE-89)

Na linha 6 de `app.py`:

```python
query = f"SELECT * FROM usuarios WHERE usuario = '{usuario}' AND senha = '{senha}'"
```

**O problema:** o código usa uma *f-string* para juntar diretamente o texto digitado pelo usuário dentro da consulta SQL. Em vez de separar **o comando** (estrutura da query) dos **dados** (valores de `usuario` e `senha`), tudo vira uma única string que o banco interpreta como código.

---

## 2. Como ela pode ser explorada

De forma conceitual, uma pessoa mal-intencionada pode digitar nos campos de login caracteres que fazem parte da sintaxe SQL — por exemplo, aspas para "fechar" o texto antes da hora, operadores lógicos para alterar a condição `WHERE`, ou marcadores de comentário para ignorar o restante da consulta (como a checagem de senha).

Com isso, os impactos possíveis incluem:

- **Quebra de autenticação (*authentication bypass*):** fazer a consulta retornar sempre um registro válido e entrar em uma conta sem saber a senha real.
- **Vazamento de informações:** alterar a consulta para inferir ou extrair dados de outras linhas ou tabelas do banco.

> **Detalhe técnico do SQLite:** o `cursor.execute()` do Python não permite executar várias instruções SQL separadas por `;` de uma só vez, o que reduz o risco de comandos encadeados destrutivos — mas a manipulação da lógica da consulta e o bypass de login continuam funcionando.

---

## 3. Técnica correspondente no MITRE ATT&CK

- **T1190 — Exploit Public-Facing Application** (tática: *Initial Access* / Acesso Inicial)

O MITRE ATT&CK (base pública que cataloga táticas e técnicas usadas em ataques reais) enquadra a exploração de vulnerabilidades em aplicações expostas — como APIs e telas de login — nessa técnica, sendo **SQL Injection** um dos vetores mais comuns.

Na classificação de fraquezas de código (CWE):
- **CWE-89:** *Improper Neutralization of Special Elements used in an SQL Command* (SQL Injection)
- **CWE-256:** *Plaintext Storage of a Password* (ponto adicional abaixo)

---

## 4. Outros pontos de AppSec no mesmo arquivo

1. **Senha comparada em texto puro (`CWE-256`):** a query testa `senha = '{senha}'`, o que indica que as senhas estariam salvas legíveis no banco. Se o arquivo `banco.db` vazar, todas as senhas ficam expostas. O correto é guardar apenas um **hash** (uma impressão digital matemática irreversível) com **salt** (um valor aleatório único por usuário).
2. **Fechamento inseguro da conexão:** se ocorrer qualquer erro em `cursor.execute()`, a linha `conexao.close()` nunca executa.
3. **`SELECT *`:** traz todas as colunas da tabela sem necessidade. É melhor pedir só o campo necessário (`senha_hash`).
4. **Falta de validação básica:** se `usuario` ou `senha` chegarem vazios ou não forem texto (`None`, por exemplo), a função faz uma consulta inútil ou quebra.
5. **Tempo de resposta e força bruta:** quando o usuário não existe, retornar rápido demais pode revelar se aquele login está cadastrado (*user enumeration*). Em sistemas reais, vale adicionar controle de taxa de tentativas (*rate limiting*) fora dessa função.

---

## 5. Código reescrito de forma segura

A versão abaixo usa apenas a biblioteca padrão do Python: **consulta parametrizada** (o banco trata `usuario` estritamente como dado, nunca como comando SQL), **hash `scrypt` com salt aleatório**, **comparação em tempo constante** (`hmac.compare_digest`, que evita vazamento por tempo de resposta) e fechamento garantido com `closing`:

```python
from contextlib import closing
import hashlib
import hmac
import secrets
import sqlite3

DB_PATH = "banco.db"


def gerar_hash_senha(senha: str) -> str:
    """Gera um hash scrypt com salt aleatório para salvar no banco no cadastro."""
    salt = secrets.token_bytes(16)
    hash_bytes = hashlib.scrypt(
        senha.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=32,
    )
    return f"{salt.hex()}:{hash_bytes.hex()}"


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Compara a senha informada com o hash salvo em tempo constante."""
    try:
        salt_hex, hash_esperado_hex = hash_armazenado.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        hash_esperado = bytes.fromhex(hash_esperado_hex)
    except ValueError:
        return False

    if not salt or not hash_esperado:
        return False

    hash_calculado = hashlib.scrypt(
        senha.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=len(hash_esperado),
    )
    return hmac.compare_digest(hash_calculado, hash_esperado)


def login(usuario: str, senha: str) -> bool:
    """Autentica o usuário com consulta parametrizada e verificação de hash."""
    if not isinstance(usuario, str) or not isinstance(senha, str):
        return False
    if not usuario or not senha:
        return False

    query = "SELECT senha_hash FROM usuarios WHERE usuario = ?"

    with closing(sqlite3.connect(DB_PATH)) as conexao:
        cursor = conexao.cursor()
        cursor.execute(query, (usuario,))
        resultado = cursor.fetchone()

    if resultado is None:
        return False

    senha_hash = resultado[0]
    if not isinstance(senha_hash, str):
        return False

    return verificar_senha(senha, senha_hash)
```

### Observações práticas

- Ao adotar esse código, a tabela `usuarios` precisa ter a coluna `senha_hash` preenchida com o resultado de `gerar_hash_senha()` no cadastro (e não mais a senha em texto puro).
- Em projetos de produção, bibliotecas dedicadas como **`argon2-cffi`** ou **`bcrypt`** são ainda mais recomendadas para hash de senhas.

---

## Para se aprofundar

Se quiser praticar mais revisão de código seguro e mapeamento de vulnerabilidades, vale procurar na plataforma da [DIO](https://dio.me) por um **Curso**, **Formação** ou **Desafio de Projeto** focado em Segurança da Informação, Cibersegurança ou desenvolvimento seguro.
