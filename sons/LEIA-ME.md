# Banco de sons do estúdio

Efeitos sonoros que já testamos em vídeo e que podem ser reusados. Cada som tem nota de 1 a 5, licença, autor, link da página original e os vídeos em que foi usado. Tudo fica em `catalogo.json`; os arquivos ficam em `arquivos/<categoria>/`.

## Como usar

```bash
node scripts/sons.mjs listar              # tudo
node scripts/sons.mjs listar rugido       # filtra por id, categoria, tag ou observação
node scripts/sons.mjs buscar "dragon roar" --n 8 --max 10   # procura na Openverse, só CC0
node scripts/sons.mjs baixar <id> --categoria monstros --tags rugido,dragao --nota 4 --obs "..."
node scripts/sons.mjs local arquivo.mp3 --id meu-som --categoria ambiente --licenca "..." --fonte elevenlabs
node scripts/sons.mjs usar <id> "Nome do vídeo (data)"
```

A busca é melhor em inglês. Antes de baixar, confira o som: duração, pico abaixo de 0 dB, fundo sem chiado. O que for testado e não servir vai para `descartados` no catálogo, com o motivo, para ninguém avaliar de novo.

## Licenças

- **CC0**: domínio público. Pode usar em vídeo monetizado sem dar crédito. É o padrão da busca.
- **CC BY**: pode usar, mas o crédito ao autor é obrigatório na descrição. O catálogo marca `credito_obrigatorio`.
- **ElevenLabs**: gerado na conta do estúdio. O uso comercial depende do plano da conta no momento da geração.

A busca usa a API pública da [Openverse](https://openverse.org), que indexa o [Freesound](https://freesound.org) e outros acervos abertos, sem chave.
