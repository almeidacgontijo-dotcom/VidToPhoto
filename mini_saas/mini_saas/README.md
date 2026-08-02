# Vídeo → Fotos

Mini-app: você sobe um vídeo, ele é transcrito, o roteiro é reescrito com personagens
diferentes (Claude), e as imagens de cada cena vão aparecendo, uma por uma, na aba
**Fotos** (Nano Banana Pro / Gemini).

## Rodando localmente (pra testar antes de subir na nuvem)

```bash
# 1. instalar ffmpeg no sistema
# Mac:    brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg

# 2. instalar dependências Python
pip install -r requirements.txt

# 3. configurar chaves
cp .env.example .env
# edite o .env com suas chaves reais (veja onde pegar cada uma mais abaixo)
export $(cat .env | xargs)   # no Windows use outro método de carregar variáveis de ambiente

# 4. rodar
uvicorn app.main:app --reload
```

Abra `http://localhost:8000` — sobe o vídeo na aba Upload, acompanha as fotos
aparecendo na aba Fotos.

## Onde pegar cada chave

| Chave | Onde pegar |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com |
| `OPENAI_API_KEY` | platform.openai.com |
| `GEMINI_API_KEY` | aistudio.google.com/apikey |

## Deploy gratuito no Render

O Render tem um plano free de verdade (sem cartão de crédito), que roda o app a
partir do `Dockerfile` já incluso aqui. **Única desvantagem do plano free**: o
servidor "dorme" depois de ~15 min sem uso, e demora uns 30-50s pra acordar no
próximo acesso — normal pra esse tipo de app pessoal/teste.

### Passo a passo

1. Crie uma conta grátis em **render.com** (dá pra entrar direto com GitHub)
2. Suba essa pasta inteira (`mini_saas/`) pra um repositório no seu GitHub
   - Se não tiver Git configurado: `git init && git add . && git commit -m "primeiro commit"`
     depois crie um repo vazio no GitHub e siga as instruções que ele mostra pra
     conectar (`git remote add origin ...` e `git push`)
3. No painel do Render, clique em **New +** → **Blueprint**
4. Selecione o repositório que você acabou de subir — o Render vai detectar
   automaticamente o arquivo `render.yaml` que já está nessa pasta
5. Ele vai pedir pra você preencher 3 variáveis de ambiente
   (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`) — cole suas chaves reais
6. Clique em **Apply** / **Deploy**

Em alguns minutos (ele precisa buildar a imagem Docker com ffmpeg) o Render te dá uma
URL pública tipo `https://video-para-fotos.onrender.com` — é esse link que você acessa
de qualquer lugar, inclusive do celular.

### Se preferir não usar Git/GitHub

O Render também aceita deploy direto via `render deploy` usando a CLI deles, mas o
fluxo por GitHub é de longe o mais simples pra quem não mexe com isso no dia a dia.

## Limitações importantes

- **Armazenamento não é permanente**: no plano free do Render, o disco é apagado
  toda vez que o serviço reinicia ou faz um novo deploy. As fotos de jobs antigos
  somem depois de um restart. Isso é o esperado pra um protótipo/uso pessoal — se
  quiser manter as fotos pra sempre, o próximo passo seria conectar um storage
  externo (ex: Cloudflare R2, que também tem tier grátis generoso).
- **Um vídeo por vez, de forma simples**: o processamento roda em thread dentro do
  mesmo processo do servidor. Pra uso pessoal ou com poucos amigos usando ao mesmo
  tempo funciona bem; não é pensado pra centenas de usuários simultâneos.
- **Sem autenticação**: qualquer pessoa com o link consegue subir vídeo e ver as
  fotos geradas nesse link. Se isso for um problema, dá pra adicionar uma senha
  simples depois — é só avisar.
- **Custo das APIs continua sendo por uso**: o Render é grátis, mas Anthropic,
  OpenAI e Gemini cobram por chamada, como sempre. Veja os preços atualizados no
  site de cada um.

## Estrutura do projeto

```
app/
  main.py        -> servidor FastAPI (rotas de upload e status)
  jobs.py         -> gerencia cada vídeo enviado como um "job" em background
  config.py       -> lê as chaves de API
  transcrever.py  -> transcrição do vídeo (Whisper)
  roteiro.py      -> reescrita do roteiro (Claude)
  imagens.py      -> geração de imagem por cena (Nano Banana Pro)
  static/
    index.html    -> frontend (aba Upload + aba Fotos)
    jobs/         -> onde as imagens geradas ficam salvas (por job)
Dockerfile         -> imagem usada no deploy (inclui ffmpeg)
render.yaml         -> configuração de deploy automático no Render
requirements.txt
```
