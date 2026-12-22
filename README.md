# Fundamentalis

**Parte de um julgado brasileiro e encontra a doutrina ligada a ele**, dizendo sempre *por que* cada obra aparece.

> Versão 0.1, experimental.

| Tipo de ligação | O que significa | Confiança |
|---|---|---|
| Citada no acórdão | O tribunal registra a obra no campo "Doutrina" da ficha | Alta |
| Comenta o julgado | O título ou o resumo do trabalho menciona o julgado | Alta |
| Indício de citação | A busca no texto integral apontou o julgado | Conferir |
| Mesmo tema | Só semelhança de assunto | Sugestão |

## Experimente sem internet

Requer Python 3.10 ou mais recente. Não há nada para instalar.

```
python3 -m fundamentalis exemplos/adi-6387.txt --catalogo exemplos/catalogo.json --foco "consentimento algoritmo consumidor"
```

Abra o `relatorio.html` gerado. O exemplo é a ADI 6387 (STF, 2020), com metadados reais.

## Use com outro julgado

1. Na [pesquisa do STF](https://jurisprudencia.stf.jus.br), abra o acórdão em "Resultado completo".
2. Copie a página inteira e salve como texto, por exemplo `meu-julgado.txt`.
3. Crie uma chave gratuita em [openalex.org](https://openalex.org) e rode:

```
export OPENALEX_API_KEY="sua-chave"
python3 -m fundamentalis meu-julgado.txt --foco "termos da sua pesquisa"
```

Não publique a sua chave.

## Limites

- Lê apenas fichas do STF, copiadas à mão. O programa não raspa o site do tribunal.
- Muitas obras citadas são livros sem versão aberta: aparece a referência, não o texto.
- A ausência de resultado não prova que não exista doutrina sobre o tema.
- O programa não diz se o autor apoia ou critica o julgado.
- As referências em ABNT são geradas a partir de metadados e precisam de conferência.
- O OpenAlex não cobre todas as revistas jurídicas brasileiras.

## Próximos passos

- [ ] Ler o PDF e mostrar o trecho e a página em que o julgado é citado
- [ ] Oasisbr como segunda fonte (teses, dissertações e revistas nacionais)
- [ ] Acórdãos do STJ, pelo portal de dados abertos
- [ ] Base de ligações conferidas por especialistas, para medir os acertos
- [ ] Interface para quem não usa o terminal

## Testes

```
python3 -m pip install pytest
python3 -m pytest
```

## Dados e licença

Código sob licença MIT. Metadados do [OpenAlex](https://openalex.org) (CC0). O projeto não redistribui PDFs.
