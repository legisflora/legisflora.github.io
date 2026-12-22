# Fundamentalis

**Pesquisa um tema jurídico e liga doutrina e jurisprudência brasileiras**, dizendo sempre *por que* cada resultado aparece.

Comece pelo tema ("obsolescência programada") ou por um julgado ("ADI 6387").

> Versão 0.1, experimental.

**[▶ Abrir a ferramenta no navegador](https://htmlpreview.github.io/?https://github.com/brenooto/fundamentalis/blob/main/fundamentalis.html)**

| Tipo de ligação | O que significa | Confiança |
|---|---|---|
| Citada no acórdão | O tribunal registra a obra no campo "Doutrina" da ficha | Alta |
| Comenta o julgado | O título ou o resumo do trabalho menciona o julgado | Alta |
| Indício de citação | A busca no texto integral apontou o julgado | Conferir |
| Mesmo tema | Só semelhança de assunto | Sugestão |

## Use no navegador

Use o link acima ou baixe [`fundamentalis.html`](https://raw.githubusercontent.com/brenooto/fundamentalis/main/fundamentalis.html) e abra com dois cliques. Não há nada para instalar.

- **Só o tema:** traz a doutrina, os julgados que ela menciona, expressões equivalentes e links para a pesquisa do STJ e do STF já preenchida.
- **Com um julgado:** traz a doutrina ligada a ele. Colando a ficha do STF, aparecem também as obras citadas pelos ministros.

As expressões equivalentes ficam em [`tela/sinonimos.json`](tela/sinonimos.json). Sugestões são bem-vindas, e não é preciso programar.

## Pela linha de comando, sem internet

Requer Python 3.10 ou mais recente. Não há nada para instalar.

```
python3 -m fundamentalis exemplos/adi-6387.txt --catalogo exemplos/catalogo.json --foco "consentimento algoritmo consumidor"
```

Abra o `relatorio.html` gerado. O exemplo é a ADI 6387 (STF, 2020), com metadados reais.

## Use com outro julgado

1. Na [pesquisa do STF](https://jurisprudencia.stf.jus.br), abra o acórdão em "Resultado completo".
2. Copie a página inteira e salve como texto, por exemplo `meu-julgado.txt`.
3. Rode o comando abaixo. A chave gratuita do [openalex.org](https://openalex.org) é opcional e aumenta o limite diário:

```
export OPENALEX_API_KEY="sua-chave"
python3 -m fundamentalis meu-julgado.txt --foco "termos da sua pesquisa"
```

Não publique a sua chave.

## Limites

- A pesquisa por tema não lista os acórdãos dentro da tela: abre a pesquisa oficial do tribunal.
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
- [ ] Acórdãos do STJ dentro da tela, pelo portal de dados abertos
- [ ] Base de ligações conferidas por especialistas, para medir os acertos
- [x] Interface para quem não usa o terminal

## Testes

```
python3 -m pip install pytest
python3 -m pytest
```

A tela é montada a partir de `tela/`. Depois de alterá-la, rode `python3 tela/montar.py`.
Com o Node.js instalado, os testes também conferem se a tela e o programa dão o mesmo resultado.

## Dados e licença

Código sob licença MIT. Metadados do [OpenAlex](https://openalex.org) (CC0). O projeto não redistribui PDFs. A tela usa as fontes Inter Tight e Manufacturing Consent, sob a SIL Open Font License (textos em [`tela/fontes/`](tela/fontes/)).
