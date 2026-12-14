# ASCII Universe Profile (português)

Um README de perfil do GitHub que conta a sua história de dev como **a criação de um universo**, tudo em ASCII:
big bang, a primeira página em HTML, os primeiros mundos, um `git log` se escrevendo, um navio de contêineres,
uma galáxia com todas as tecnologias que você usa em órbita e **você**, feito de pó de estrelas, acenando no fim.

Embaixo, um **painel animado** com dados reais do GitHub: contribuições, sequência de dias, melhor mês,
linguagens por número de projetos e no que você está trabalhando agora.

- **Sem JavaScript, sem vídeo, sem serviço externo.** É tudo SVG + CSS, então roda dentro do README.
- **Versões clara e escura**, escolhidas sozinhas pelo tema de quem visita.
- **Todo o texto fica num arquivo só** (`config.json`). Há um exemplo completo em português em `examples/pt-BR.json`.
- **O painel se atualiza sozinho** todo dia, por uma GitHub Action.

## Como usar

1. Clique em **Use this template** e dê ao repositório novo **exatamente o seu nome de usuário do GitHub**
   (é isso que faz ele virar o README do seu perfil).
2. Clone e instale as duas dependências de Python: `pip install -r requirements.txt`
3. Edite o **`config.json`** (ou copie o `examples/pt-BR.json` por cima dele): sua história nas legendas,
   suas tecnologias nos anéis da galáxia, seu usuário e seus projetos em `panel`.
4. *(Opcional, mas é a melhor parte)* faça o **seu personagem**. Grave um vídeo de 5 a 8 segundos fazendo
   um movimento simples (acenar, sorrir, balançar a cabeça) que termine na mesma pose em que começou.
   Sem vídeo? Anime uma foto sua com qualquer ferramenta de imagem para vídeo.
   ```sh
   python3 tools/character.py meu-video.mp4 --crop 1100:720:180:0   # o crop é opcional
   ```
   Precisa do `ffmpeg`. No Mac, o recorte usa o Vision da Apple; em outros sistemas,
   rode `pip install rembg onnxruntime` antes. Sem personagem, a última cena mostra só as frases finais.
5. Gere tudo:
   ```sh
   python3 tools/universe.py
   python3 tools/panel.py        # precisa de `gh auth login` ou GH_TOKEN
   ```
6. Troque este guia pelo seu perfil e envie: `mv PROFILE.md README.md`, depois commit e push.
7. *(Opcional)* Para a atualização diária do painel contar o trabalho privado, crie um token pessoal
   só de leitura e salve como secret do repositório com o nome **`PANEL_TOKEN`**.

As cenas, os campos de cada uma e as cores estão explicados no [README em inglês](README.md#the-scenes).

Feito por [Ariel Calebe](https://github.com/ACalebe). Licença MIT.
