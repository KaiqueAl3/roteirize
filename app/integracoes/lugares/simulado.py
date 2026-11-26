"""Base local de pontos turísticos (valores aproximados)."""
from __future__ import annotations

from app.compartilhado.tipos import Coordenada, Dinheiro
from app.modulos.destinos.api import CategoriaPOI as C
from app.modulos.destinos.api import PontoInteresseDTO

# (id, nome, categoria, lat, lon, duração_min, custo_R$, coberto, avaliação)
_BASE = {
    "rio-de-janeiro": [
        ("rj-cristo", "Cristo Redentor", C.CULTURA, -22.9519, -43.2105, 150, 100, False, 4.8),
        ("rj-paodeacucar", "Bondinho Pão de Açúcar", C.NATUREZA, -22.9486, -43.1566, 150, 180, False, 4.8),
        ("rj-amanha", "Museu do Amanhã", C.CULTURA, -22.8941, -43.1797, 120, 30, True, 4.6),
        ("rj-copacabana", "Praia de Copacabana", C.PRAIA, -22.9711, -43.1822, 180, 0, False, 4.7),
        ("rj-botanico", "Jardim Botânico", C.NATUREZA, -22.9674, -43.2245, 120, 67, False, 4.7),
        ("rj-selaron", "Escadaria Selarón", C.CULTURA, -22.9153, -43.1791, 45, 0, False, 4.5),
        ("rj-colombo", "Confeitaria Colombo", C.GASTRONOMIA, -22.9052, -43.1768, 75, 90, True, 4.6),
        ("rj-pedrabonita", "Trilha da Pedra Bonita", C.AVENTURA, -22.9876, -43.2836, 180, 0, False, 4.8),
        ("rj-aquario", "AquaRio", C.ENTRETENIMENTO, -22.8935, -43.1925, 120, 150, True, 4.5),
        ("rj-saocristovao", "Feira de São Cristóvão", C.GASTRONOMIA, -22.8970, -43.2210, 120, 80, True, 4.4),
        ("rj-mar", "Museu de Arte do Rio (MAR)", C.CULTURA, -22.8966, -43.1820, 90, 20, True, 4.5),
        ("rj-ipanema", "Praia de Ipanema", C.PRAIA, -22.9868, -43.2050, 180, 0, False, 4.8),
    ],
    "gramado": [
        ("gr-lagonegro", "Lago Negro", C.NATUREZA, -29.3870, -50.8690, 90, 30, False, 4.6),
        ("gr-minimundo", "Mini Mundo", C.ENTRETENIMENTO, -29.3800, -50.8780, 90, 70, False, 4.6),
        ("gr-ruacoberta", "Rua Coberta", C.COMPRAS, -29.3770, -50.8750, 60, 0, True, 4.5),
        ("gr-snowland", "Snowland", C.ENTRETENIMENTO, -29.3460, -50.8350, 240, 300, True, 4.4),
        ("gr-caracol", "Parque do Caracol (Canela)", C.NATUREZA, -29.3110, -50.8530, 150, 90, False, 4.8),
        ("gr-fondue", "Jantar de fondue", C.GASTRONOMIA, -29.3780, -50.8770, 120, 180, True, 4.5),
        ("gr-vinicola", "Vinícola (Vale dos Vinhedos)", C.GASTRONOMIA, -29.1650, -51.5470, 180, 150, True, 4.7),
        ("gr-tirolesa", "Tirolesa e arvorismo", C.AVENTURA, -29.3600, -50.8600, 120, 160, False, 4.5),
        ("gr-catedral", "Catedral de Pedra (Canela)", C.CULTURA, -29.3640, -50.8130, 45, 0, True, 4.7),
        ("gr-chocolate", "Fábrica de chocolate", C.GASTRONOMIA, -29.3820, -50.8800, 60, 40, True, 4.3),
    ],
    "capitolio": [
        ("cp-canions", "Passeio de lancha nos Cânions de Furnas", C.NATUREZA, -20.6560, -46.2930, 180, 150, False, 4.9),
        ("cp-mirante", "Mirante dos Cânions", C.NATUREZA, -20.6500, -46.2900, 60, 20, False, 4.8),
        ("cp-lagoaazul", "Cachoeira Lagoa Azul", C.NATUREZA, -20.5950, -46.0900, 150, 40, False, 4.7),
        ("cp-trilhadosol", "Trilha do Sol", C.AVENTURA, -20.6200, -46.1100, 180, 60, False, 4.7),
        ("cp-tirolesa", "Tirolesa sobre o lago", C.AVENTURA, -20.6450, -46.2800, 60, 120, False, 4.6),
        ("cp-peixe", "Almoço com peixe do lago", C.GASTRONOMIA, -20.6150, -46.0500, 90, 80, True, 4.5),
        ("cp-queijo", "Rota do queijo canastra", C.GASTRONOMIA, -20.5000, -46.1500, 120, 60, True, 4.6),
        ("cp-centro", "Centro histórico e artesanato", C.COMPRAS, -20.6150, -46.0500, 60, 0, True, 4.2),
    ],
}


class LugaresSimulados:
    def buscar_pontos(self, *, destino_id: str, centro: Coordenada, raio_km: float) -> list[PontoInteresseDTO]:
        return [
            PontoInteresseDTO(
                id=pid,
                nome=nome,
                categoria=cat,
                coordenada=Coordenada(lat, lon),
                duracao_media_min=dur,
                custo_estimado=Dinheiro.de_reais(custo),
                ambiente_coberto=coberto,
                avaliacao=nota,
            )
            for pid, nome, cat, lat, lon, dur, custo, coberto, nota in _BASE.get(destino_id, [])
        ]
