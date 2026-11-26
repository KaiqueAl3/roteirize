from __future__ import annotations

from app.compartilhado.erros import NaoEncontrado
from app.compartilhado.tipos import Coordenada
from app.modulos.destinos.api import DestinoDTO, PontoInteresseDTO
from app.modulos.destinos.portas import ProvedorLugares

# Catálogo inicial (em produção: tabela no banco do módulo Destinos).
_CATALOGO = [
    DestinoDTO(id="rio-de-janeiro", nome="Rio de Janeiro", uf="RJ", coordenada=Coordenada(-22.9068, -43.1729)),
    DestinoDTO(id="gramado", nome="Gramado", uf="RS", coordenada=Coordenada(-29.3746, -50.8764)),
    DestinoDTO(id="capitolio", nome="Capitólio", uf="MG", coordenada=Coordenada(-20.6150, -46.0500)),
]


class ServicoDestinos:
    """Implementa o contrato ConsultaDestinos."""

    def __init__(self, lugares: ProvedorLugares, raio_km: float = 25.0) -> None:
        self._lugares = lugares
        self._raio_km = raio_km
        self._destinos = {d.id: d for d in _CATALOGO}

    def listar(self) -> list[DestinoDTO]:
        return list(self._destinos.values())

    def obter_destino(self, destino_id: str) -> DestinoDTO:
        destino = self._destinos.get(destino_id)
        if not destino:
            raise NaoEncontrado(f"Destino '{destino_id}' não encontrado")
        return destino

    def pontos_de_interesse(self, destino_id: str) -> list[PontoInteresseDTO]:
        destino = self.obter_destino(destino_id)
        return self._lugares.buscar_pontos(destino_id=destino.id, centro=destino.coordenada, raio_km=self._raio_km)
