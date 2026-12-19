# Skills do DIO Agent

## O que é uma skill

Uma **skill** é um guia passo a passo que ensina o agente a executar uma tarefa específica bem feita. Em vez de deixar o agente improvisar, a skill dá um processo claro a seguir.

Cada skill fica em uma pasta com um arquivo `SKILL.md`, no formato do padrão aberto de skills para agentes. O que faz o DIO Agent usar a skill é o registro dela no `AGENTS.md`.

## Como o agente usa as skills

O estudante não precisa "chamar" a skill. Basta conversar de forma natural. O agente identifica a necessidade e aplica a skill certa por trás dos panos.

Por exemplo, se o estudante diz "não sei por onde começar", o agente usa a skill de plano de estudos.

A lista oficial de skills, com quando usar cada uma, fica na seção **Skills** do [`AGENTS.md`](../AGENTS.md).

## Como criar uma nova skill

1. Crie uma pasta dentro de `skills/` com um nome curto em inglês (ex.: `study-plan`).
2. Adicione um arquivo `SKILL.md` com o cabeçalho (`name`, igual ao nome da pasta, e `description`, que diz quando usar a skill) e o processo passo a passo. Use as skills existentes como modelo.
3. Registre a skill em dois lugares: na tabela da seção **Skills** do `AGENTS.md`, para o agente saber quando usá-la, e na tabela de skills do `README.md`, para o estudante saber que ela existe.

Mantenha a skill curta e direta. Ela é lida pelo agente a cada uso, então cada linha a mais custa tokens.

---

## Especialização: Análise de Vulnerabilidades (Desafio 3 — Bootcamp Santander de Cibersegurança/DIO)

**Agente/harness usado:** Google Antigravity.

### A especialização dada ao agente, e por quê

Adicionei ao DIO Agent uma skill de **Análise de Vulnerabilidades**, que o orienta a agir como um especialista em AppSec: investigar o contexto antes de agir, classificar a vulnerabilidade em impacto/probabilidade/severidade, e só então orientar a correção — nunca entregando uma resposta pronta sem entender a situação. Dei ênfase a vulnerabilidades relacionadas a **manipulação de arquivos** (Path Traversal, upload inseguro, deserialização), por ser minha área de maior interesse dentro de cibersegurança.

### Arquivos criados ou alterados

| Arquivo | O que é |
|---|---|
| `skills/vulnerability-analysis/SKILL.md` | Roteiro que o agente segue ao analisar uma vulnerabilidade |
| `skills/vulnerability-analysis/README.md` | Explicação da skill para humanos |
| `agent/knowledge/security-basics.md` | Conceitos de vulnerabilidade, ameaça, risco, Tríade CIA e boas práticas de manipulação de arquivos |
| `agent/persona.md` | Trecho novo explicando quando o agente assume o papel de especialista em AppSec |
| `AGENTS.md` | Nova linha na tabela de skills, apontando para a skill de Análise de Vulnerabilidades |

### Como rodar o agente no harness

1. Clone este repositório.
2. Abra a pasta no [Google Antigravity](https://antigravity.google/docs) (ou qualquer harness compatível com o padrão `AGENTS.md`, como Claude Code).
3. O harness lê o `AGENTS.md` automaticamente ao abrir o projeto — o agente já nasce como o DIO Agent especializado.
4. Peça para o agente analisar um arquivo com uma vulnerabilidade (ex.: "Analise o app.py como especialista em AppSec").

### Melhoria escolhida

Além da skill obrigatória, escolhi 3 evoluções sugeridas no desafio:
- **Testar a skill com outro cenário:** além do SQL Injection (`app.py`), testei a skill contra um segundo cenário de upload de arquivo inseguro (`upload.py`), onde o agente identificou corretamente Path Traversal (CWE-22) e upload sem restrição (CWE-434).
- **Padronizar o formato de saída:** a skill obriga o agente a sempre responder na ordem Impacto → Probabilidade → Severidade, para facilitar comparação entre casos.
- **Levar a revisão para o fluxo de desenvolvimento (DevSecOps):** a skill reforça que toda alteração de código deve passar por uma nova análise antes de ser considerada corrigida — simulando um gate de revisão de segurança antes do merge.

### Evidências

- `Prints/primeiro prompt.png` — primeira análise do `app.py` (SQL Injection), mostrando o agente perguntando o contexto antes de agir.
- `Prints/Resultado_correção.png` — correção aplicada e revalidação confirmando o SQL Injection mitigado.
- `Prints/Skill criada.png` — skill de Análise de Vulnerabilidades criada no projeto.
- `Prints/prompt de teste após criar skill.png` e `Prints/arquivo do prompt de teste e prompt de correção.png` — teste da skill no segundo cenário (`upload.py`), incluindo o Path Traversal identificado.
- `prompts/resultado primeiro pront analise-seguranca-app.md` — análise completa de segurança do `app.py`.
- `prompts/analise-seguranca-upload.md` — análise completa de segurança do `upload.py`.
- `prompts/revalidacao-seguranca-upload.md` — revalidação confirmando a correção do `upload.py`.
