import { useCallback, useRef, useState } from 'react';
import { ErroContrato, ErroHttp, enviarMensagem } from './api/chat';
import { Cabecalho } from './components/Cabecalho';
import { Composer } from './components/Composer';
import { Inspecionar, type Inspecao } from './components/Inspecionar';
import { Mensagens, type Mensagem } from './components/Mensagens';
import { TelaVazia } from './components/Sugestoes';
import { useSessao } from './hooks/useSessao';
import { useStatusBackend } from './hooks/useStatusBackend';

let contador = 0;
const novoId = () => `m${Date.now()}-${contador++}`;

function tentarJson(texto: string): unknown {
  try {
    return JSON.parse(texto);
  } catch {
    return texto;
  }
}

export default function App() {
  const { sessionId, novaSessao } = useSessao();
  const online = useStatusBackend();
  const [mensagens, setMensagens] = useState<Mensagem[]>([]);
  const [enviando, setEnviando] = useState(false);
  const [inspecao, setInspecao] = useState<Inspecao | null>(null);
  const [painelAberto, setPainelAberto] = useState(false);
  const campoRef = useRef<HTMLTextAreaElement>(null);

  // Respostas de uma conversa antiga (antes de "Nova conversa") são descartadas.
  const sessaoAtual = useRef(sessionId);
  sessaoAtual.current = sessionId;

  const adicionar = (m: Mensagem) => setMensagens((atual) => [...atual, m]);

  const enviar = useCallback(
    async (texto: string) => {
      const sessao = sessionId;
      adicionar({ id: novoId(), papel: 'usuario', texto });
      setEnviando(true);
      try {
        const { resposta, bruto, latenciaMs } = await enviarMensagem(sessao, texto);
        if (sessaoAtual.current !== sessao) return;
        adicionar({ id: novoId(), papel: 'agente', resposta });
        setInspecao({ bruto, latenciaMs, status: 200 });
      } catch (erro) {
        if (sessaoAtual.current !== sessao) return;
        if (erro instanceof ErroHttp) {
          adicionar({ id: novoId(), papel: 'erro', texto: erro.message, detalhe: erro.corpo.slice(0, 600) || undefined });
          setInspecao({ bruto: tentarJson(erro.corpo), latenciaMs: null, status: erro.status });
        } else {
          const texto = erro instanceof Error ? erro.message : String(erro);
          adicionar({ id: novoId(), papel: 'erro', texto });
          setInspecao({ bruto: { erro: texto }, latenciaMs: null, status: erro instanceof ErroContrato ? 200 : null });
        }
      } finally {
        if (sessaoAtual.current === sessao) setEnviando(false);
      }
    },
    [sessionId],
  );

  const novaConversa = () => {
    novaSessao();
    setMensagens([]);
    setInspecao(null);
    setEnviando(false);
    campoRef.current?.focus();
  };

  const escolherSugestao = (pergunta: string) => {
    void enviar(pergunta);
    campoRef.current?.focus();
  };

  return (
    <div className="app">
      <Cabecalho online={online} onNovaConversa={novaConversa} />

      <main className="principal">
        <div className="coluna">
          {mensagens.length === 0 && !enviando && <TelaVazia onEscolher={escolherSugestao} desabilitado={enviando} />}
          <Mensagens mensagens={mensagens} digitando={enviando} />
        </div>
      </main>

      <div className="rodape-chat">
        <div className="coluna">
          <Inspecionar aberto={painelAberto} onAlternar={() => setPainelAberto((a) => !a)} inspecao={inspecao} />
          <Composer ref={campoRef} enviando={enviando} onEnviar={(t) => void enviar(t)} />
        </div>
      </div>

      <footer className="rodape">AI AGENTS, KNOWLEDGE MANAGEMENT AND PROMPT ENGINEERING · AULA 02</footer>
    </div>
  );
}
