from pathlib import Path
import uuid

UPLOAD_FOLDER = Path("uploads")
TAMANHO_MAXIMO_BYTES = 5 * 1024 * 1024  # 5 MB
EXTENSOES_PERMITIDAS = {".txt", ".png", ".jpg", ".jpeg", ".pdf"}

ASSINATURAS_MAGICAS = {
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".pdf": (b"%PDF-",),
}


def _validar_conteudo(extensao: str, conteudo: bytes) -> None:
    """Valida o conteúdo real do arquivo (magic bytes ou UTF-8 para .txt)."""
    if extensao == ".txt":
        if b"\x00" in conteudo:
            raise ValueError("Conteúdo inválido para arquivo .txt.")
        try:
            conteudo.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Arquivo .txt deve usar codificação UTF-8 válida.") from exc
        return

    assinaturas = ASSINATURAS_MAGICAS.get(extensao, ())
    if not any(conteudo.startswith(sig) for sig in assinaturas):
        raise ValueError(f"O conteúdo do arquivo não corresponde à extensão {extensao}.")


def salvar_arquivo(nome_arquivo: str, conteudo: bytes) -> str:
    """Salva um arquivo validado dentro de UPLOAD_FOLDER usando nome aleatório."""
    if not isinstance(nome_arquivo, str) or not nome_arquivo.strip():
        raise ValueError("Nome de arquivo inválido.")
    if "\x00" in nome_arquivo:
        raise ValueError("Nome de arquivo contém caractere nulo inválido.")

    if not isinstance(conteudo, (bytes, bytearray)):
        raise ValueError("Conteúdo deve ser do tipo bytes.")
    conteudo_bytes = bytes(conteudo)

    if len(conteudo_bytes) == 0:
        raise ValueError("Arquivo vazio não é permitido.")
    if len(conteudo_bytes) > TAMANHO_MAXIMO_BYTES:
        raise ValueError("Arquivo excede o tamanho máximo permitido (5 MB).")

    # Rejeita separadores de diretório e caminhos relativos/absolutos (cross-platform)
    if (
        "/" in nome_arquivo
        or "\\" in nome_arquivo
        or ":" in nome_arquivo
        or nome_arquivo != Path(nome_arquivo).name
        or ".." in Path(nome_arquivo).parts
    ):
        raise ValueError("Caminho de arquivo inválido.")

    extensao = Path(nome_arquivo).suffix.lower()
    if extensao not in EXTENSOES_PERMITIDAS:
        raise ValueError(f"Extensão não permitida: {extensao or '(sem extensão)'}.")

    _validar_conteudo(extensao, conteudo_bytes)

    pasta_base = UPLOAD_FOLDER.resolve()
    pasta_base.mkdir(parents=True, exist_ok=True, mode=0o700)

    nome_seguro = f"{uuid.uuid4().hex}{extensao}"
    caminho_final = (pasta_base / nome_seguro).resolve()

    if not caminho_final.is_relative_to(pasta_base):
        raise ValueError("Tentativa de gravar arquivo fora do diretório permitido.")

    # Modo "xb" cria o arquivo exclusivamente, evitando sobrescrita
    with open(caminho_final, "xb") as f:
        f.write(conteudo_bytes)

    return str(caminho_final)
