# Legisflora

**Pesquisa um tema jurídico e liga doutrina e jurisprudência brasileiras**, dizendo sempre *por que* cada resultado aparece.

Comece pelo tema ("obsolescência programada") ou por um julgado ("ADI 6387").

> Versão 0.1, experimental.

**[▶ Abrir a ferramenta no navegador](https://legisflora.github.io)**

| Tipo de ligação | O que significa | Confiança |
|---|---|---|
| Citada no acórdão | O tribunal registra a obra no campo "Doutrina" da ficha | Alta |
| Comenta o julgado | O título ou o resumo do trabalho menciona o julgado | Alta |
| Indício de citação | A busca no texto integral apontou o julgado | Conferir |
| Mesmo tema | Só semelhança de assunto | Sugestão |

## Use no navegador

Use o link acima ou baixe [`index.html`](https://raw.githubusercontent.com/legisflora/legisflora.github.io/main/docs/index.html) e abra com dois cliques. Não há nada para instalar.

- **Só o tema:** traz as ementas do STJ com a citação pronta para copiar, a doutrina, os julgados que ela menciona, expressões equivalentes e links para a pesquisa do STJ e do STF já preenchida.
- **Com um julgado:** traz a doutrina ligada a ele. Colando a ficha do STF, aparecem também as obras citadas pelos ministros.

As expressões equivalentes ficam em [`tela/sinonimos.json`](tela/sinonimos.json). Sugestões são bem-vindas, e não é preciso programar.

## Pela linha de comando, sem internet

Requer Python 3.10 ou mais recente. Não há nada para instalar.

```
python3 -m legisflora exemplos/adi-6387.txt --catalogo exemplos/catalogo.json --foco "consentimento algoritmo consumidor"
```

Abra o `relatorio.html` gerado. O exemplo é a ADI 6387 (STF, 2020), com metadados reais.

## Use com outro julgado

1. Na [pesquisa do STF](https://jurisprudencia.stf.jus.br), abra o acórdão em "Resultado completo".
2. Copie a página inteira e salve como texto, por exemplo `meu-julgado.txt`.
3. Rode o comando abaixo. A chave gratuita do [openalex.org](https://openalex.org) é opcional e aumenta o limite diário:

```
export OPENALEX_API_KEY="sua-chave"
python3 -m legisflora meu-julgado.txt --foco "termos da sua pesquisa"
```

Não publique a sua chave.

## Limites

- Dentro da tela aparecem só recursos especiais da Segunda Seção e da Terceira e Quarta Turmas do STJ, e apenas os que o tribunal inclui na sua base de jurisprudência. Para o resto, a tela abre a pesquisa oficial.
- Os dados abertos do STJ não trazem o estado de origem. Ele é deduzido das citações entre os próprios acórdãos (cerca de metade dos casos); nos demais, a citação sai sem o estado e a tela avisa.
- Lê apenas fichas do STF, copiadas à mão. O programa não raspa o site do tribunal.
- Muitas obras citadas são livros sem versão aberta: aparece a referência, não o texto.
- A ausência de resultado não prova que não exista doutrina sobre o tema.
- O programa não diz se o autor apoia ou critica o julgado.
- As referências em ABNT são geradas a partir de metadados e precisam de conferência.
- O OpenAlex não cobre todas as revistas jurídicas brasileiras.

## Próximos passos

- [ ] Ler o PDF e mostrar o trecho e a página em que o julgado é citado
- [ ] Oasisbr como segunda fonte (teses, dissertações e revistas nacionais)
- [x] Pesquisa só pelo tema
- [x] Ementas do STJ dentro da tela, com a citação pronta para copiar
- [ ] Ementas das demais turmas do STJ
- [ ] Base de ligações conferidas por especialistas, para medir os acertos
- [x] Interface para quem não usa o terminal

## Testes

```
python3 -m pip install pytest
python3 -m pytest
```

A tela é montada a partir de `tela/`. Depois de alterá-la, rode `python3 tela/montar.py`.
Com o Node.js instalado, os testes também conferem se a tela e o programa dão o mesmo resultado.

## Ementas do STJ

Ficam em `docs/dados/`, preparadas a partir do [portal de dados abertos do STJ](https://dadosabertos.web.stj.jus.br). Para atualizar, rode em *Actions* o fluxo `dados-stj`, que grava o resultado no ramo de mesmo nome, ou faça no seu computador:

```
python3 dados/baixar_stj.py stj
python3 dados/montar_stj.py stj
python3 tela/montar.py
```

## Dados e licença

Código sob licença MIT. Metadados do [OpenAlex](https://openalex.org) (CC0). Ementas do Superior Tribunal de Justiça, Portal de Dados Abertos (CC BY). O projeto não redistribui PDFs. A tela usa Inter Tight e Instrument Serif. O logotipo foi desenhado a partir de Newsreader. As três fontes usam a SIL Open Font License (textos em [`tela/fontes/`](tela/fontes/)).

O arquivo `tela/galeria.webp` reúne as três imagens ilustrativas da capa, geradas para o projeto. A página incorpora a galeria, o logotipo e as fontes no próprio HTML.
