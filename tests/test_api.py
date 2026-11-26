"""Teste de ponta a ponta pela API HTTP (todos os módulos integrados)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.container import montar
from app.main import criar_app


def test_fluxo_completo(relogio):
    container = montar(modo="simulado", relogio=relogio, eventos_assincronos=True)
    cliente = TestClient(criar_app(container))

    assert cliente.post("/auth/cadastro", json={"nome": "Kaique", "email": "k@exemplo.com", "senha": "segredo123"}).status_code == 201
    token = cliente.post("/auth/login", json={"email": "k@exemplo.com", "senha": "segredo123"}).json()["token"]
    auth = {"Authorization": f"Bearer {token}"}

    destinos = cliente.get("/destinos").json()
    assert {d["id"] for d in destinos} >= {"gramado", "capitolio"}

    r = cliente.post("/roteiros", headers=auth, json={
        "destino_id": "gramado", "data_inicio": "2027-01-15", "data_fim": "2027-01-17",
        "orcamento_reais": 1200, "perfil": "gastronomico"})
    assert r.status_code == 201, r.text
    roteiro = r.json()
    assert len(roteiro["dias"]) == 3 and roteiro["narrativa"]

    ofertas = cliente.get(f"/reservas/ofertas/{roteiro['id']}", headers=auth).json()
    reserva = cliente.post("/reservas", headers=auth, json={"roteiro_id": roteiro["id"], "oferta_id": ofertas[0]["id"]})
    assert reserva.status_code == 201 and reserva.json()["status"] == "confirmada"

    container.barramento.aguardar_entregas()
    assuntos = [n["assunto"] for n in container.canal_notificacao.enviadas]
    assert "Reserva confirmada" in assuntos and any("Gramado" in a for a in assuntos)


def test_erros_de_dominio_viram_status_http(relogio):
    cliente = TestClient(criar_app(montar(modo="simulado", relogio=relogio)))
    assert cliente.get("/roteiros", headers={"Authorization": "Bearer invalido"}).status_code == 401
    assert cliente.get("/destinos/atlantida/pontos").status_code == 404
