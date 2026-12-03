from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.routes.hospede_routes import router as hospede_router
from app.routes.quarto_routes import router as quarto_router
from app.routes.reserva_routes import router as reserva_router

DIRETORIO_DADOS_PADRAO = Path("dados")


def criar_app(diretorio_dados: str | Path = DIRETORIO_DADOS_PADRAO) -> FastAPI:
    """Cria e configura a aplicação FastAPI com repositório JSON e handlers de erro."""
    aplicacao = FastAPI(title="API de Gerenciamento de Pousada")
    aplicacao.state.diretorio_dados = Path(diretorio_dados)

    @aplicacao.exception_handler(NaoEncontradoError)
    async def tratar_nao_encontrado(
        _request: Request, erro: NaoEncontradoError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": erro.mensagem},
        )

    @aplicacao.exception_handler(ConflitoError)
    async def tratar_conflito(
        _request: Request, erro: ConflitoError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": erro.mensagem},
        )

    @aplicacao.exception_handler(DadoInvalidoError)
    async def tratar_dado_invalido(
        _request: Request, erro: DadoInvalidoError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": erro.mensagem},
        )

    aplicacao.include_router(quarto_router)
    aplicacao.include_router(hospede_router)
    aplicacao.include_router(reserva_router)
    return aplicacao


app = criar_app()
