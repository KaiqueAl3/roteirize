"""Gera o diagrama de sequência "gerar roteiro" (docs/diagramas/sequencia_gerar_roteiro.png).
Uso: python ferramentas/diagrama_sequencia.py  (executar dentro de docs/diagramas)
"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
P = ["App\n(cliente)", "roteiros/rotas.py\n(adaptador HTTP)", "ServicoRoteiros\n(aplicação)", "Destinos\n(ConsultaDestinos)",
     "Portas externas\nClima · Rotas · IA", "PlanejadorRoteiros\n(domínio puro)", "Repositório\nRoteiros", "Barramento\nde eventos", "Notificações\n(assinante)"]
M = [(0,1,"1. POST /roteiros (JSON)",False),(1,2,"2. gerar(SolicitacaoRoteiro)",False),
     (2,3,"3. obter_destino() / pontos_de_interesse()",False),(2,4,"4. previsao()  [cache + disjuntor + fallback]",False),
     (2,5,"5. planejar(pontos, previsões, tempo_deslocamento)",False),(5,4,"5.1 tempo_deslocamento_min()",False),
     (2,4,"6. narrar()  [LLM ou modelo de texto]",False),(2,6,"7. salvar(roteiro)",False),
     (2,7,"8. publicar(RoteiroGerado) após salvar",False),(2,1,"9. Roteiro",True),(1,0,"10. 201 Created",True),
     (7,8,"assíncrono: ao_gerar_roteiro(evento)",False)]
fig, ax = plt.subplots(figsize=(16,8.6), dpi=170)
xs = [i*1.9 for i in range(len(P))]; top = 0
for x,p in zip(xs,P):
    ax.add_patch(FancyBboxPatch((x-0.82,top-0.05),1.64,0.85,boxstyle="round,pad=0.02,rounding_size=0.08",fc="#438DD5" if "Servico" in p else "#85BBF0",ec="#2E6DA4"))
    ax.text(x,top+0.37,p,ha="center",va="center",fontsize=8.6,color="white" if "Servico" in p else "black",family="DejaVu Sans")
    ax.plot([x,x],[top-0.05,-len(M)*0.62-0.6],ls="--",color="#999",lw=0.8)
for i,(a,b,t,ret) in enumerate(M):
    y = -0.55 - i*0.62
    col = "#B8860B" if "assíncrono" in t or "publicar" in t else ("#666" if ret else "#222")
    ax.annotate("",xy=(xs[b],y),xytext=(xs[a],y),arrowprops=dict(arrowstyle="-|>",color=col,lw=1.2,ls="--" if ret or "assíncrono" in t else "-"))
    ax.text((xs[a]+xs[b])/2,y+0.08,t,ha="center",va="bottom",fontsize=8,color=col,family="DejaVu Sans")
ax.set_xlim(-1,xs[-1]+1); ax.set_ylim(-len(M)*0.62-0.7,1.0); ax.axis("off")
plt.tight_layout(); plt.savefig("sequencia_gerar_roteiro.png",bbox_inches="tight",facecolor="white")
