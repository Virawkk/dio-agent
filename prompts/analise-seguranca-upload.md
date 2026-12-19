# Análise de Segurança (AppSec) — `upload.py`

Análise do arquivo [`upload.py`](./upload.py) seguindo o roteiro da skill de **Análise de Vulnerabilidades** (`skills/vulnerability-analysis/SKILL.md`), sem aplicar correções nem sugerir comandos antes da confirmação do contexto completo.

---

## 1. Contexto (a confirmar)

Antes de fechar a classificação de risco e partir para a correção, não se deve assumir se o código está em produção ou teste. Pontos a confirmar:

1. Onde esse código roda hoje (ex.: servidor exposto na internet, rede interna, laboratório isolado ou apenas estudo local)?
2. Quem tem acesso a essa função/upload (qualquer pessoa na internet, usuários autenticados, apenas o desenvolvedor) e qual tipo de dado/arquivo é manipulado?
3. Os arquivos salvos em `uploads/` são apenas armazenados ou também servidos/executados por alguma aplicação web?

---

## 2. Vulnerabilidades identificadas

Trecho analisado em [`upload.py`](./upload.py) (linhas 5 a 9):

```python
def salvar_arquivo(nome_arquivo, conteudo):
    caminho = os.path.join(UPLOAD_FOLDER, nome_arquivo)
    with open(caminho, "wb") as f:
        f.write(conteudo)
    return caminho
```

Duas falhas principais ligadas à manipulação de arquivos:

1. **Path Traversal — CWE-22** (linha 6)
   O código monta o caminho do arquivo usando `os.path.join(UPLOAD_FOLDER, nome_arquivo)` diretamente com uma entrada externa. Isso abre brecha para:
   - sequências como `../` para "subir" diretórios e sair da pasta `uploads`;
   - **caminhos absolutos**: no Python, `os.path.join("uploads", "/outro/lugar")` simplesmente descarta `"uploads"` e usa o caminho absoluto inteiro.

2. **Upload de arquivo sem restrição — CWE-434** (linhas 7–8)
   O código grava qualquer conteúdo (`conteudo`), com qualquer nome e extensão, sem validar tipo real, tamanho ou se já existe um arquivo com aquele nome (o que permite sobrescrita silenciosa).

### Mapeamento no MITRE ATT&CK (quando aplicável ao cenário)

- **T1190 — Exploit Public-Facing Application** (*Initial Access*): caso essa função esteja exposta em uma aplicação web ou API pública.
- **T1505.003 — Server Software Component: Web Shell** (*Persistence*): *apenas* se a pasta de destino permitir execução pelo servidor web e um arquivo executável for enviado sem validação.

---

## 3. Avaliação nos 3 eixos (preliminar)

*(Sujeita a ajuste conforme o contexto confirmado na seção 1.)*

- **Impacto:** **Alto.** Pela Tríade CIA, afeta principalmente a **Integridade** (sobrescrita de arquivos existentes ou gravação fora da pasta esperada), pode comprometer a **Disponibilidade** (esgotamento de disco sem limite de tamanho ou sobrescrita de arquivos da aplicação) e, dependendo do que o servidor fizer com o arquivo salvo, pode abrir caminho para execução de código e quebra de **Confidencialidade**.
- **Probabilidade:** **Alta** (caso exposta). Não exige ferramentas especializadas nem técnicas complexas: basta controlar o valor de `nome_arquivo` e/ou `conteudo`. Se exigir autenticação ou estiver restrita a um ambiente isolado, a probabilidade cai.
- **Severidade:** **Alta** (podendo chegar a **Crítica** se o serviço estiver exposto na internet e a pasta permitir execução de arquivos, ou ser menor em um laboratório local isolado).

---

## 4. Princípios para a correção (não aplicada ainda)

Princípio central: **nunca confiar no nome, na extensão ou no conteúdo declarado de um arquivo vindo de fora.**

Pontos que a correção precisa cobrir:

1. **Path Traversal (`../` e caminhos absolutos):** não usar o nome original diretamente para montar o caminho final. O ideal é gerar um nome aleatório (ou extrair só o nome base e sanitizar) e validar que o caminho resolvido realmente continua dentro de `UPLOAD_FOLDER`.
2. **Validação de extensão e tipo MIME (e conteúdo real):** manter uma *allowlist* (lista positiva) apenas dos formatos realmente necessários — conferindo também o conteúdo real do arquivo (não só a extensão, que é fácil de falsificar) e definindo um limite máximo de tamanho.
3. **Permissões de escrita:** aplicar o princípio do menor privilégio — a aplicação deve ter permissão de escrita *somente* na pasta de upload, sem poder alterar código ou configurações.
4. **Execução vs. armazenamento:** deixar explícito se o arquivo é apenas guardado (o ideal é salvar fora da área executável/pública do servidor web, sem nunca executar o conteúdo enviado).

---

## 5. Próximos passos

1. Confirmar o contexto da seção 1 (onde roda, quem acessa, dados envolvidos e se o arquivo é executado ou apenas armazenado).
2. Definir se a correção será tentada pelo estudante (com dicas graduais) ou aplicada em conjunto.
3. **Revalidar** o código após qualquer correção aplicada, confirmando explicitamente se as vulnerabilidades originais (`CWE-22` e `CWE-434`) foram mitigadas.
