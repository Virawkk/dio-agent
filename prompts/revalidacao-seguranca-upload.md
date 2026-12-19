# Revalidação de Segurança (AppSec) — `upload.py`

Registro da correção aplicada e da revalidação de [`upload.py`](./upload.py), seguindo a etapa 5 (**Revalide**) da skill de **Análise de Vulnerabilidades** (`skills/vulnerability-analysis/SKILL.md`).

> **Contexto confirmado:**
> - **Onde roda:** laboratório de estudo local, não exposto na internet.
> - **Quem acessa:** apenas o próprio desenvolvedor.
> - **Uso dos arquivos:** apenas armazenados (não são executados por nenhuma aplicação).

---

## 1. O que foi alterado em `upload.py`

- **Proteção contra Path Traversal (`CWE-22`):**
  - Rejeita caractere nulo (`\x00`), separadores de diretório (`/`, `\`), `:`, caminhos com `..` e qualquer nome diferente de `Path(nome_arquivo).name`.
  - Não usa o nome original para salvar: gera um nome aleatório com `uuid.uuid4().hex` + extensão já validada.
  - Resolve ambos os caminhos com `.resolve()` e confirma com `caminho_final.is_relative_to(pasta_base)` que o arquivo final continua dentro de `UPLOAD_FOLDER`.

- **Proteção contra Upload sem Restrição (`CWE-434`):**
  - Valida tipo (`bytes`/`bytearray`), impede arquivo vazio e limita o tamanho a **5 MB**.
  - Aplica *allowlist* de extensões (`.txt`, `.png`, `.jpg`, `.jpeg`, `.pdf`).
  - Verifica o conteúdo real (*magic bytes* para PNG/JPG/PDF e ausência de byte nulo + UTF-8 válido para `.txt`).

- **Prevenção de sobrescrita e menor privilégio:**
  - Usa o modo `"xb"` (criação exclusiva) para nunca sobrescrever arquivo existente.
  - Cria `UPLOAD_FOLDER` com `mode=0o700` (em Linux/macOS restringe o acesso ao dono; no Windows, as permissões dependem das ACLs do sistema).

---

## 2. Revalidação (testes após a correção)

Testes executados em diretório temporário validando uploads legítimos (`.txt`, `.png`, `.pdf`) e **13 casos inválidos/maliciosos**:

| Caso testado | Resultado |
|---|---|
| `../../evil.txt`, `..\evil.txt`, `/etc/passwd`, `C:\evil.txt`, `a\x00.txt` | **Bloqueado** (`ValueError`) |
| `shell.py`, `sem_extensao` | **Bloqueado** (`ValueError`) |
| `falso.png`, `falso.jpg`, `falso.pdf` (conteúdo diferente da extensão) | **Bloqueado** (`ValueError`) |
| `binario.txt` (bytes inválidos/nulos) | **Bloqueado** (`ValueError`) |
| `vazio.txt` e arquivo acima de 5 MB | **Bloqueado** (`ValueError`) |
| `nota.txt`, `img.png`, `doc.pdf` (arquivos válidos) | **Salvos** em `UPLOAD_FOLDER` com nomes UUID |

### Confirmação explícita

- **Path Traversal (`CWE-22`):** **Mitigado.** A combinação de bloqueio de separadores/caminhos, geração de nome aleatório (UUID) e checagem final com `is_relative_to()` impede gravação fora de `UPLOAD_FOLDER`.
- **Upload sem restrição (`CWE-434`):** **Mitigado para este cenário.** Extensão, assinatura/conteúdo básico, tamanho e criação exclusiva bloqueiam tipos não autorizados e arquivos disfarçados.

---

## 3. Reavaliação nos 3 eixos (pós-correção e com contexto real)

- **Impacto:** **Baixo.** Os arquivos ficam isolados em pasta local, não são executados e não há sobrescrita de outros arquivos.
- **Probabilidade:** **Baixa.** Acesso restrito ao ambiente de estudo local, somado às validações de caminho, extensão, conteúdo e tamanho.
- **Severidade:** **Baixa** (risco residual adequado para laboratório local).

---

## 4. Cuidados adicionais caso o código saia do laboratório

- Usar um caminho absoluto para `UPLOAD_FOLDER`, fora da raiz pública do servidor web.
- Configurar ACLs/permissões restritivas no sistema operacional (especialmente no Windows).
- Complementar a checagem de *magic bytes* com validação mais profunda (ex.: reprocessar imagens com biblioteca dedicada ou aplicar varredura antimalware se houver upload de terceiros).
