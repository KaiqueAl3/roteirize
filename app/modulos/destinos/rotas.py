from __future__ import annotations

from fastapi import APIRouter

from app.modulos.destinos.servico import ServicoDestinos


def criar_router(servico: ServicoDestinos) -> APIRouter:
    router = APIRouter(prefix="/destinos", tags=["Destinos"])

    @router.get("")
    def listar() -> list[dict]:
        return [{"id": d.id, "nome": d.nome, "uf": d.uf} for d in servico.listar()]

    @router.get("/{destino_id}/pontos")
    def pontos(destino_id: str) -> list[dict]:
        return [
            {
                "id": p.id,
                "nome": p.nome,
                "categoria": p.categoria.value,
                "duracao_media_min": p.duracao_media_min,
                "custo_estimado": str(p.custo_estimado),
                "coberto": p.ambiente_coberto,
                "avaliacao": p.avaliacao,
            }
            for p in servico.pontos_de_interesse(destino_id)
        ]

    return router
