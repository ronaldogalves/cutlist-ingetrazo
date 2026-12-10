# Cut List para IngeTrazo — guia de uso

*Também em [English](user-guide.md) e [Español](user-guide.es.md).*
Para a versão 0.2.8, IngeTrazo 0.6.5.1.

O Cut List transforma um modelo de móvel na lista de peças a cortar,
envia essa lista para o fornecedor que corta as suas chapas e desenha os
planos de corte para a sua própria serra.

![Um plano de corte](images/cutting-diagram.png)

## 1. Instalar

1. Baixe `cutlist-0.2.8.zip` na página de
   [Releases](https://github.com/ronaldogalves/cutlist-ingetrazo/releases)
   — ou instale o **Cut List** pelo gerenciador de extensões do IngeTrazo.
2. À mão: no IngeTrazo, **Extensões ▸ Abrir pasta de plugins**,
   descompacte ali, de modo que a pasta tenha `cutlist/__init__.py`, e
   reinicie o IngeTrazo.

O Cut List aparece como uma aba no painel lateral e em **Extensões ▸ Cut
List**.

## 2. Como modelar para a lista de corte

- **Uma peça, um grupo ou componente.** Cada chapa cortada é um grupo ou
  componente próprio. Um armário pode ser um grupo com as suas peças
  dentro; o Cut List lê as peças de dentro (os grupos mais internos são
  as peças).
- **Dê nome às peças.** O nome é o que a oficina vê. Peças sem nome
  aparecem como "Grupo #1", "Grupo #2"… e guardam o seu número.
- **Pinte as faces, não só as peças.** O Cut List lê o modelo como o
  marceneiro pinta: o material das faces grandes é a chapa, um material
  diferente numa face é laminado ou lâmina, um material numa borda
  estreita é fita de borda. O laminado pintado numa face também entra
  na seção desse laminado, uma peça por face, com o tamanho da chapa
  mais a sobra do laminado, e é distribuído nas suas chapas como o
  laminado desenhado à parte. A chapa pode ser modelada com ou sem a
  espessura do laminado.
- **Laminado sobre várias chapas.** Quando as chapas são empilhadas e
  coladas, e depois laminadas ou encabeçadas como uma só, desenhe o
  laminado ou a fita como um objeto próprio sobre a pilha — um grupo com
  uma única face (uma superfície 2D) ou um sólido de até 2 mm — e pinte-o
  com o material do revestimento ou da fita. Ele é listado como uma peça:
  o laminado numa seção própria (distribuído nas chapas dele, quando
  definidas), a fita nas fitas a comprar. As chapas de baixo mantêm o
  tamanho. Pinte as faces das chapas *ou* desenhe uma peça sobre elas,
  não os dois: os dois juntos são marcados como *laminado em dobro*.
- **Etiquetas** podem deixar coisas fora da lista (paredes,
  eletrodomésticos): use o botão **Etiquetas** no painel.

## 3. Primeiro uso: o que entra na lista

Na primeira vez em que você clica em **Atualizar**, o Cut List pergunta o
que ler: a seleção ou o modelo inteiro, grupos simples também ou só
componentes, e quais etiquetas deixar de fora. Marque "não mostrar de
novo" e ele lembra; mude depois em **Ajustes…**.

## 4. Materiais: diga uma vez o que cada um é

Abra **Materiais…**. À esquerda, todos os materiais encontrados nas
peças do modelo inteiro (seja o que for que esteja selecionado ou
deixado de fora por etiqueta) e os já configurados para ele; à direita,
o que ele é:

| O que é | Significa |
|---|---|
| **Chapa** | a chapa que é cortada (MDF, compensado, MDP…) |
| **Revestimento** | laminado, fórmica ou lâmina colada numa face |
| **Fita de borda** | fita numa borda |
| **Só aparência** | uma textura que só mostra algo (a borda do compensado) |
| **Ignorar** | não se corta: vidro, ferragens, paredes |

Para uma **chapa** você também pode definir:

- **Espessuras** em que ela vem (ex.: `15; 18`): uma peça modelada com
  14 mm numa chapa de 15 mm é então marcada *espessura fora da lista*.
- **Chapas em que vem**: o tamanho real da chapa, não refilado. Um
  tamanho só para algumas espessuras vai na última coluna (ex.: `3; 6`).
  **Modelos ▾** salva tamanhos com um nome e os aplica a vários materiais
  de uma vez — selecione-os antes com Ctrl+clique.
- **Serra** e **refilo**, quando esta chapa precisa de outros que não os
  padrões.
- **Sobremedida de corte**: toda peça desta chapa é cortada maior nesta
  medida, para levar à medida depois. O modelo mantém a medida acabada.

Para uma **fita de borda**:

- **Espessura** e **largura** (ex.: 0,45 e 22 mm), e a **folga para
  acabamento** (2 mm por padrão, somando os dois lados): uma peça mais
  grossa que largura − folga é marcada *fita estreita demais* — uma fita
  de 22 mm serve até 20 mm. Crie uma fita por largura que você usa (22,
  30…) e pinte a certa.
- **Sobremedida** por borda (a sobra refilada depois de colar),
  **perda %** e o **comprimento do rolo** se você compra em rolos — tudo
  opcional.
- **Cortar a chapa menor pela espessura da fita**: para fitas grossas; a
  serra recebe a medida menor, a lista mantém a acabada.

"Usar estes materiais também nos meus outros modelos" (marcado) os põe
na sua biblioteca: todo modelo com um material do mesmo nome parte dela.
Na lista, *minha biblioteca* e *só neste modelo* dizem de onde vem cada
configuração; *não configurado* é um material ainda por decidir.

## 5. Lendo a lista

As peças são agrupadas por **chapa e espessura**; peças iguais são uma
linha com quantidade. Colunas: **Peça** (a letra, a mesma dos planos de
corte), nome, quantidade, comprimento, largura, espessura, **bordas** com
fita (C1/C2 as compridas, L1/L2 as curtas, vistas da face 1), **faces**
(revestimentos) e **notas**.

**Precisa de atenção** lista o que o Cut List não adivinha: peças que não
são retangulares, várias chapas fundidas num só grupo, peças sem
material, acabamentos não configurados, espessuras fora da lista. Nada
some em silêncio; **Excluídas** lista o que você ou um material deixou de
fora.

**Fitas de borda a comprar**, numa tabela própria abaixo da lista: a
largura de cada fita, quantas bordas, os metros a comprar (em negrito) e
os rolos, quando definidos. Clique numa fita para ver as peças que a
levam. Uma fita com largura *não definida* não é conferida com a
espessura das peças.

Clique numa linha para ver as peças destacadas no modelo.

## 6. Ajustes da peça

Clique com o botão direito numa linha (ou em peças no modelo) ▸ **Ajustes
da peça…**: veio no comprimento ou na largura, se pode girar na chapa,
deixar fora da lista, inverter a face 1, uma nota, a **sobremedida de
corte** da própria peça e os valores dos seus campos personalizados. Cada
mudança é um passo de desfazer.
Com o veio na largura, a tabela mostra esse lado em Comprimento (e as
fitas junto), marcado "veio ↔": o lado do veio vem sempre primeiro, como
nas exportações para fornecedores e nos planos de corte.

**Campos personalizados** (cliente, ambiente…) são definidos em
**Ajustes…**: um valor para o modelo, regras por etiqueta ou um valor por
peça.

## 7. Exportar para um fornecedor

**Exportar…** grava a lista do jeito que o seu fornecedor quer. Um
**perfil** guarda todas as regras: colunas e a sua ordem, cabeçalho,
separador, codificação, unidades, arredondamento, nomes de arquivo.
Perfis prontos:

- **CorteCloud** — copie para a área de transferência e cole na janela de
  importação do CorteCloud (ou abra o arquivo do Excel e cole de lá).
- **Leo Madeiras** — um CSV para a importação no site da Leo.
- **Simple CSV** — para todo o resto.

Mude um perfil e **Salvar**, ou **Salvar como…** um novo; **Importar…**
aceita vários arquivos de perfil de uma vez, **Exportar perfil…**
compartilha um. A prévia mostra exatamente o que será gravado; problemas
(um código de fornecedor faltando, um caractere que a codificação do
arquivo não aceita) são listados e travam a exportação até serem
corrigidos. Desmarque chapas para deixá-las fora desta exportação.
"Também um arquivo com as fitas de borda a comprar" grava os totais de
fita junto da lista.

## 8. Planos de corte

**Planos…** distribui cada chapa nas suas folhas para uma seccionadora ou
serra de bancada. Chapas sem tamanho são perguntadas uma vez (Cancelar
para tudo).

- **Chapas** à esquerda, com folhas e quanto é aproveitado.
- **A serra**: primeiros cortes no comprimento, na transversal (mais
  fácil quando se corta sozinho) ou o melhor dos dois; 2, 3 ou 4 etapas
  de corte; espessura da serra; refilo nas quatro bordas ou em duas.
  **Refazer o plano** aplica.
- **Sobras da oficina**: pedaços que você já tem, usados antes das
  chapas inteiras e nunca refilados.

Nas chapas:

- **Passe o mouse sobre uma peça**: a sua medida e os cortes que a
  liberam, cada um com a distância para pôr na guia; ela também acende no
  modelo. Peças selecionadas no modelo acendem no plano.
- **Passe o mouse sobre um corte**: a etapa, a distância da guia e o
  comprimento. Um primeiro corte atravessa a chapa inteira, então
  qualquer um deles pode ser o primeiro — para dividir uma chapa grande
  em duas antes do resto.
- **Botão direito numa peça**: trocar o veio (todas as cópias, ou só
  esta), permitir ou proibir girar, ajustes da peça, deixar fora deste
  plano, mostrar no modelo. Uma mudança na peça é um passo de desfazer, e
  o plano é refeito para as mesmas peças.

## 9. Imprimir

Escolha o papel (A4, Carta), o tamanho do texto (**Grande**, ou
**Compacto** para menos páginas), se chapas iguais aparecem uma vez só
(×n), uma página de totais, posições dos cortes na borda, os cortes em
ordem sob cada chapa ("1 Corte no comprimento 645 · 2 Corte na largura 1982…": onde pôr
a guia, a partir da borda do pedaço que está sendo cortado); depois
**PDF…** ou **SVG…**. Os planos na tela seguem essas
opções conforme você as marca. Toda página diz "Página n de N" com o modelo, a
chapa e a data, para que folhas espalhadas na oficina possam ser
reordenadas.

## 10. Etiquetas

**Etiquetas…** (no painel, ou na janela dos planos) faz uma etiqueta
para cada peça. Escolha a folha de etiquetas (folhas Pimaco e Avery em A4
ou Carta, ou **Folha personalizada…** com as suas medidas) e **Começar na
etiqueta** numa folha já usada. Cada etiqueta traz a letra da peça, nome
e medida, material e espessura, o modelo e os seus campos
personalizados, "3 de 4" e um pequeno desenho com as bordas com fita e o
veio. Dos planos, as etiquetas saem em ordem de chapa e dizem de qual
chapa cada peça sai. **Contornar cada etiqueta** imprime as molduras,
para testar antes em papel comum.

## 11. Salvar um plano

**Salvar plano…** guarda o plano no modelo (salvo junto com o arquivo).
**Planos salvos ▾** o reabre exatamente como era — mesmo que a
distribuição saísse diferente hoje. Se o modelo mudou desde então, a
janela diz quais peças mudaram de medida ou sumiram, e **Refazer o plano
para estas peças** as distribui de novo.

## 12. Apoiar o Cut List

O Cut List é gratuito. **Extensões ▸ Cut List ▸ Apoiar o Cut List…** (ou
o link no pé do painel) mostra como ajudar: PIX (chave `5cebc350-88a6-4bb2-b2e9-08e82b33f36a`) ou
GitHub Sponsors. Nada muda na extensão de um jeito ou de outro.

## 13. Bom saber

- A lista, os planos e as etiquetas seguem as unidades do modelo, salvo
  o que for definido em **Ajustes…**. As medidas nas janelas são
  digitadas em milímetros, ou em polegadas num modelo em polegadas
  (`3/4`, `1 1/2`, `23 9/16"`, `8'`); uma unidade digitada à mão sempre
  vale (`18mm`, `3/4"`).
- Madeira maciça é listada mas ainda não distribuída; os planos são para
  serra, não para nesting de CNC.
- Arquivos `.skp` chegam ao IngeTrazo sem a hierarquia de grupos, e
  grupos e componentes não ficam separados: confira *Precisa de atenção*.
- Dúvidas, erros e perfis para outros fornecedores:
  [github.com/ronaldogalves/cutlist-ingetrazo](https://github.com/ronaldogalves/cutlist-ingetrazo/issues).
