from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, Image, HRFlowable)
from reportlab.graphics.shapes import Drawing, String, Line, Rect
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import black, white
import os, hashlib

OUT='/mnt/data/relatorio_tecnico_sbc.pdf'
PAGE=A4

# Use a metrically compatible Times-family font where available.
font_regular='/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf'
font_bold='/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf'
font_italic='/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf'
if os.path.exists(font_regular):
    pdfmetrics.registerFont(TTFont('SBC-Times',font_regular))
    pdfmetrics.registerFont(TTFont('SBC-Times-Bold',font_bold))
    pdfmetrics.registerFont(TTFont('SBC-Times-Italic',font_italic))
    F='SBC-Times'; FB='SBC-Times-Bold'; FI='SBC-Times-Italic'
else:
    F='Times-Roman'; FB='Times-Bold'; FI='Times-Italic'

# Formatação aplicada conforme as especificações do documento SBC fornecido:
# A4, coluna única, margens 3,5 cm (superior), 2,5 cm (inferior) e 3 cm (laterais),
# Times 12 pt no corpo, títulos e legendas com tamanhos especificados, sem cabeçalho,
# rodapé ou paginação. O arquivo recebido é o guia PDF de formatação, não um modelo
# editável .doc; por isso, o conteúdo é composto em PDF com as regras descritas nele.
doc=SimpleDocTemplate(OUT,pagesize=PAGE,rightMargin=3*cm,leftMargin=3*cm,
                      topMargin=3.5*cm,bottomMargin=2.5*cm,
                      title='Evolução e otimização de um ERP de varejo com árvore AVL, Merge Sort e heap binário',
                      author='Gabriel Santos Silva; Kauan dos Reis Moreira; Leonardo Maltez')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleSBC',fontName=FB,fontSize=16,leading=19,alignment=TA_CENTER,spaceBefore=12,spaceAfter=12))
styles.add(ParagraphStyle(name='Authors',fontName=FB,fontSize=12,leading=15,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name='Affil',fontName=F,fontSize=12,leading=14,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name='EmailSBC',fontName='Courier',fontSize=10,leading=12,alignment=TA_CENTER,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='BodySBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,firstLineIndent=1.27*cm,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='BodyFirstSBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,firstLineIndent=0,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='AbstractSBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,leftIndent=0.8*cm,rightIndent=0.8*cm,firstLineIndent=0,spaceBefore=3,spaceAfter=5))
styles.add(ParagraphStyle(name='KeywordsSBC',fontName=F,fontSize=12,leading=14,alignment=TA_LEFT,leftIndent=0.8*cm,rightIndent=0.8*cm,spaceBefore=0,spaceAfter=5))
styles.add(ParagraphStyle(name='Heading1SBC',fontName=FB,fontSize=13,leading=17,alignment=TA_LEFT,spaceBefore=12,spaceAfter=5,keepWithNext=True))
styles.add(ParagraphStyle(name='Heading2SBC',fontName=FB,fontSize=12,leading=14,alignment=TA_LEFT,spaceBefore=8,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='CaptionSBC',fontName='Helvetica-Bold',fontSize=10,leading=12,alignment=TA_CENTER,spaceBefore=6,spaceAfter=6,leftIndent=0.8*cm,rightIndent=0.8*cm))
styles.add(ParagraphStyle(name='SmallSBC',fontName=F,fontSize=8.5,leading=10,alignment=TA_LEFT,spaceBefore=2,spaceAfter=2))
styles.add(ParagraphStyle(name='RefSBC',fontName=F,fontSize=12,leading=14,alignment=TA_LEFT,leftIndent=0.5*cm,firstLineIndent=-0.5*cm,spaceBefore=6,spaceAfter=0))
styles.add(ParagraphStyle(name='CodeSBC',fontName=F,fontSize=10.5,leading=12.5,alignment=TA_LEFT,leftIndent=12,spaceBefore=3,spaceAfter=3))

story=[]
_first_paragraph=True
def P(txt,style='BodySBC'): story.append(Paragraph(txt,styles[style]))
def H(txt,level=1):
    global _first_paragraph
    _first_paragraph=True
    P(txt,'Heading1SBC' if level==1 else 'Heading2SBC')
def para(txt):
    global _first_paragraph
    P(txt,'BodyFirstSBC' if _first_paragraph else 'BodySBC')
    _first_paragraph=False
def caption(txt): P(txt,'CaptionSBC')
def bullet(txt): P('&bull;&nbsp;&nbsp;'+txt)
def table(data,widths=None,font=8.3,repeatRows=1):
    t=Table(data,colWidths=widths,repeatRows=repeatRows,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('FONTNAME',(0,0),(-1,-1),F),('FONTSIZE',(0,0),(-1,-1),font),
        ('LEADING',(0,0),(-1,-1),font+1.5),('TEXTCOLOR',(0,0),(-1,-1),black),
        ('BACKGROUND',(0,0),(-1,0),white),('FONTNAME',(0,0),(-1,0),FB),
        ('LINEABOVE',(0,0),(-1,0),0.8,black),('LINEBELOW',(0,0),(-1,0),0.6,black),
        ('LINEBELOW',(0,-1),(-1,-1),0.8,black),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
        ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
    ]))
    story.append(t); story.append(Spacer(1,5))

# First page
P('Evolução e otimização de um ERP de varejo com árvore AVL, Merge Sort e heap binário','TitleSBC')
P('Gabriel Santos Silva; Kauan dos Reis Moreira; Leonardo Maltez','Authors')
P('UNIFAN — Centro Universitário Nobre<br/>Algoritmos e Estruturas de Dados — 2026.2','Affil')
P('kauancaco10@gmail.com; zgabriel049@gmail.com; mwseradep@gmail.com','EmailSBC')
P('<b>Abstract.</b> This paper reports the evolution of a retail ERP system developed in Part 1. The product list was replaced by a manually implemented AVL tree, the stock report now uses Merge Sort, and the replenishment queue uses a binary max-heap. The baseline and optimized versions were compared with three dataset sizes, fixed input generation, five repetitions, and operation counts. For 10,000 records, unsuccessful searches became 268.67 times faster and ordered listing became 143.45 times faster. Queue reconstruction achieved a 4.33× speedup at this size. The results also show that additional constant costs can make more sophisticated structures slower on small datasets.','AbstractSBC')
P('<b>Keywords—</b> data structures, AVL tree, Merge Sort, binary heap, performance analysis.','KeywordsSBC')
P('<b>Resumo.</b> Este trabalho apresenta a evolução de um ERP de varejo desenvolvido na Parte 1. A lista de produtos foi substituída por uma árvore AVL implementada manualmente, o relatório de estoque passou a utilizar Merge Sort e a fila de reposição foi implementada com heap máximo binário. As versões base e otimizada foram comparadas em três volumes, com geração reprodutível de dados, cinco repetições e contagem de operações. Para 10.000 registros, buscas inexistentes ficaram 268,67 vezes mais rápidas e a listagem ordenada, 143,45 vezes mais rápida. A reconstrução da fila apresentou ganho de 4,33 vezes. Os resultados também mostram que estruturas mais sofisticadas podem ser menos vantajosas em conjuntos pequenos.','AbstractSBC')
P('<b>Palavras-chave—</b> estruturas de dados, árvore AVL, Merge Sort, heap binário, análise de desempenho.','KeywordsSBC')

H('1. Introdução')
para('O sistema desenvolvido na Parte 1 representa um ERP simplificado para uma loja varejista. Ele mantém cadastros de produtos e fornecedores, movimentações de estoque, histórico reversível por pilha, fila de prioridade para reposição e relatórios. Na versão original, os produtos eram armazenados em uma lista, a busca era sequencial e o relatório de estoque utilizava Selection Sort. Essas escolhas são simples e adequadas a volumes pequenos, mas seu custo cresce à medida que o cadastro aumenta.')
para('O objetivo desta etapa foi evoluir o ERP sem retirar suas funcionalidades, substituindo a estrutura principal por uma árvore balanceada e melhorando a ordenação e a fila de prioridade. Foram implementadas inserção, busca, remoção, balanceamento e rotações AVL; travessias em ordem, pré-ordem e pós-ordem; Merge Sort aplicado ao relatório real de estoque; e heap binário para a fila de reposição. Também foram medidos tempos e comparações em condições controladas para verificar o impacto das alterações.')
para('A eficiência algorítmica afeta o tempo de resposta, o uso de recursos e a capacidade de crescimento de um sistema. A análise assintótica permite estimar como o custo varia com o tamanho da entrada, embora fatores de implementação e constantes também influenciem os tempos observados (Cormen et al., 2022).')

H('2. Fundamentação Teórica')
H('2.1 Estruturas preservadas da Parte 1',2)
para('A versão base usa listas para produtos e fornecedores. Inserir ao final de uma lista dinâmica custa O(1) amortizado; buscar por código custa O(n); e remover custa O(n), pois é necessário localizar o registro e deslocar os seguintes (Goodrich et al., 2013). Na versão otimizada, a lista de fornecedores foi mantida; a AVL substitui apenas o cadastro principal de produtos.')
para('O histórico é uma pilha com comportamento LIFO: registrar uma movimentação acrescenta um elemento ao topo e desfazer remove o último elemento, ambos em O(1) amortizado. A pilha foi preservada. Os dicionários continuam sendo apenas o formato dos registros, não substituindo as estruturas ou algoritmos implementados.')
H('2.2 Algoritmos da versão base',2)
para('<b>Busca sequencial.</b> Percorre os registros comparando o código de cada produto com a chave. O melhor caso é O(1), quando a chave está na primeira posição; o caso médio e o pior caso são O(n), inclusive quando a chave não existe.')
para('<b>Selection Sort.</b> Em cada posição, procura o menor elemento do trecho ainda não ordenado e o troca para a posição corrente. Realiza n(n−1)/2 comparações, portanto é O(n²) nos casos melhor, médio e pior. Não é estável (Goodrich et al., 2013).')
para('<b>Fila de prioridade da base.</b> Os produtos com estoque menor ou igual ao mínimo recebem prioridade 3 (estoque zerado), 2 (abaixo do mínimo) ou 1 (igual ao mínimo). A lista é reordenada por Selection Sort, com custo O(k²), e o atendimento remove o primeiro item, operação que desloca os demais e custa O(k).')
H('2.3 Árvore binária de busca AVL',2)
para('A AVL é uma árvore binária de busca auto-balanceável: chaves menores ficam à esquerda e maiores à direita. O fator de balanceamento é a altura esquerda menos a altura direita e deve permanecer entre −1 e +1. Rotações restauram essa condição após inserções ou remoções (Adelson-Velsky e Landis, 1962; Andrade, 2026b, 2026c). Cada nó guarda o produto, os filhos e a altura.')
para('Na busca, compara-se a chave com o nó atual e segue-se para um dos filhos até encontrar a chave ou atingir um nó nulo. Na inserção, cria-se o nó na posição vazia e, no retorno da recursão, atualizam-se alturas e fatores. Na remoção, tratam-se folha, nó com um filho e nó com dois filhos; neste último caso, o sucessor em ordem substitui o nó removido. As quatro rotações possíveis são simples à direita, simples à esquerda, esquerda-direita e direita-esquerda. Cada rotação custa O(1); como a altura da AVL é O(log n), busca, inserção e remoção têm pior caso O(log n).')
H('2.4 Travessias',2)
para('Em ordem visita esquerda, nó e direita e produz chaves crescentes; pré-ordem visita o nó antes dos filhos, mostrando a hierarquia a partir da raiz; pós-ordem visita os filhos antes do nó. Cada travessia visita os n nós e custa O(n).')
H('2.5 Merge Sort',2)
para('O Merge Sort usa divisão e conquista: divide a sequência ao meio, ordena recursivamente as metades e intercala os resultados comparando os primeiros elementos disponíveis. O caso base é uma sequência com zero ou um elemento. Ao escolher o elemento da esquerda nos empates (comparação com ≤), o algoritmo é estável. Seu custo é O(n log n) nos casos melhor, médio e pior, com memória auxiliar O(n) (Cormen et al., 2022; Andrade, 2026a). No ERP, substitui o Selection Sort no relatório de produtos por estoque.')
H('2.6 Heap binário e fila de prioridade',2)
para('A fila de prioridade retira sempre o elemento de maior prioridade. O heap máximo é uma árvore binária completa armazenada em vetor, em que o pai tem prioridade não inferior à dos filhos. Para o índice i, o pai está em (i−1)//2 e os filhos em 2i+1 e 2i+2. Consultar o máximo custa O(1); inserir e remover a raiz custam O(log k), pois o elemento sobe ou desce pela altura do heap. Construir a fila por k inserções custa O(k log k) (Williams, 1964; Cormen et al., 2022). Na implementação, prioridades iguais são desempatadas pela ordem de chegada, garantindo saída determinística.')

H('3. Metodologia')
H('3.1 Preservação da versão base e preparação',2)
para('Antes das alterações, o código da Parte 1 foi mantido separado em versao_base/main.py, sem mudança de lógica, e seu hash SHA-256 foi registrado no projeto. A base utiliza lista de produtos, busca sequencial, Selection Sort no relatório de estoque e na fila de reposição; a pilha do histórico e a lista de fornecedores foram preservadas. Manter as versões em diretórios distintos evita que a otimização altere a referência de comparação. O repositório informado pelo grupo é <link href="https://github.com/kauanxxxx1/Tde-2-Algoritmo" color="black">https://github.com/kauanxxxx1/Tde-2-Algoritmo</link>.')
H('3.2 Etapas de evolução: decisões, dificuldades, soluções e validação',2)
H('3.2.1 Diagnóstico do cadastro e preservação da base',2)
para('A primeira dificuldade foi separar o que deveria ser otimizado do que precisava permanecer funcionalmente igual. A lista de produtos era utilizada por cadastro, consulta, alteração, remoção, movimentação de estoque, relatórios e fila de reposição. Substituí-la sem revisar esses pontos poderia deixar funções acessando a estrutura antiga. A solução foi centralizar as operações de produto em uma instância de ArvoreAVL e manter funções de interface, como buscar_produto, como intermediárias para a nova estrutura. A lista de fornecedores e a pilha não foram alteradas. A validação consistiu em conferir que as rotinas do ERP passaram a percorrer a árvore e que a versão base permaneceu isolada.')
H('3.2.2 Implementação e integração da árvore AVL',2)
para('A parte mais trabalhosa da AVL foi manter simultaneamente a propriedade de busca, as alturas armazenadas e os vínculos entre os nós. Uma rotação aplicada no sentido errado, ou uma altura atualizada antes de reorganizar os filhos, pode produzir uma árvore que ainda permite algumas buscas, mas deixa de estar balanceada. A solução implementada foi atualizar primeiro os vínculos da rotação, recalcular a altura do nó que desce e depois a do novo topo; no retorno das inserções e remoções, o método de balanceamento recalcula a altura e escolhe rotação simples ou dupla conforme os fatores do nó e do filho.')
para('Outro caso delicado foi a remoção de nós com dois filhos. Remover diretamente o nó sem preservar a subárvore direita poderia perder registros. A implementação localiza o menor nó da subárvore direita (sucessor em ordem), copia seu produto para o nó corrente e remove o sucessor de sua posição original. Foram considerados casos de folha, um filho, dois filhos, chave ausente e chave duplicada. A árvore também possui validar(), que verifica limites de chave, quantidade, alturas armazenadas e fator de balanceamento.')
H('3.2.3 Travessias da árvore',2)
para('As três travessias compartilham a mesma estrutura, mas a posição da visita ao nó altera a sequência resultante. Esse é o principal ponto de erro nessa etapa: trocar a ordem das chamadas recursivas pode fazer a pré-ordem ou a pós-ordem parecerem corretas em árvores pequenas e falharem em árvores com formatos diferentes. A solução foi manter três rotinas recursivas independentes e validar suas saídas em árvores com raiz, filhos e níveis distintos. A travessia em ordem também foi mantida como forma de listar produtos por código crescente.')
H('3.2.4 Substituição do Selection Sort por Merge Sort',2)
para('Na intercalação, o desafio é avançar nos dois segmentos ordenados sem pular, duplicar ou perder elementos. Também é necessário copiar o restante do segmento que não terminou primeiro. A implementação utiliza dois índices, compara os estoques, acrescenta o menor ao resultado e, ao final, copia os elementos restantes. A condição ≤ faz com que, em valores iguais, o elemento da metade esquerda seja escolhido primeiro, preservando a estabilidade. Foram verificados os casos de lista vazia, um elemento, valores repetidos, entrada já ordenada e entrada em ordem inversa.')
H('3.2.5 Otimização adicional: heap binário',2)
para('A dificuldade do heap foi manter a propriedade de máximo tanto após inserir quanto após remover. Na inserção, o item entra no fim do vetor e precisa subir enquanto for maior que o pai. Na remoção, o último item ocupa a raiz e desce trocando de posição com o maior filho. Um erro comum nesse procedimento é comparar apenas um filho ou escolher o filho errado quando ambos existem. A implementação compara os dois filhos válidos e troca com o maior. Para prioridades iguais, o critério adicional de ordem de chegada (_ordem) preserva uma sequência determinística. A fila foi validada com prioridades diferentes, empates e remoção sucessiva.')
H('3.2.6 Integração e equivalência funcional',2)
para('A integração exigiu revisar todos os pontos que antes tratavam produtos como lista. A busca passou a delegar à AVL; a remoção deixou de localizar um índice e passou a chamar remover(codigo); a listagem geral utiliza o iterador em ordem; e a atualização da fila percorre os produtos da árvore. O relatório por estoque cria uma cópia dos produtos antes de ordenar, para que a ordenação não modifique a estrutura principal. O heap também recebe uma cópia dos campos necessários à reposição e a ordem original do cadastro para desempate.')
para('A comparação entre versões deve considerar equivalência de conteúdo e regras de prioridade, não necessariamente a ordem relativa de registros empatados: o Selection Sort da base não é estável, enquanto o Merge Sort é estável e o heap aplica desempate por chegada. Assim, uma diferença de posição entre itens com o mesmo estoque ou prioridade não representa perda de registro, desde que os mesmos produtos, valores e prioridades estejam presentes.')
H('3.2.7 Validação dos casos-limite e equivalência',2)
para('A validação foi organizada em testes unitários das estruturas e em um teste de equivalência entre as versões. Na AVL, foram exercitadas as quatro configurações de rotação (LL, RR, LR e RL), a busca por chave existente e inexistente, a rejeição de código duplicado e remoções de folha, nó com um filho e nó com dois filhos. Após cada remoção, a rotina validar() conferiu a ordenação das chaves, as alturas armazenadas e o fator de balanceamento. O teste adicional com 3.000 inserções e 3.000 remoções aleatórias ampliou a cobertura de sequências que não são triviais de antecipar.')
para('Nas travessias, a saída em ordem foi comparada à sequência crescente de códigos, enquanto pré-ordem e pós-ordem tiveram sua quantidade de elementos conferida. No Merge Sort, verificou-se a ordenação crescente dos estoques, inclusive quando há valores repetidos. No heap, a remoção sucessiva confirmou a saída em prioridade decrescente, e os itens com mesma prioridade mantiveram a ordem de chegada. Esses testes tratam os pontos mais sensíveis de cada algoritmo: atualização de alturas e reconexão de subárvores, ordem das visitas recursivas, cópia dos elementos restantes na intercalação e escolha do maior filho durante a descida no heap.')
para('O teste de equivalência carregou a mesma massa de 500 produtos nas duas versões e comparou busca, conteúdo dos registros, ordenação por estoque, produtos elegíveis e prioridades da fila e remoções. A validação registrada no repositório também informa compilação sintática aprovada para os módulos e scripts, execução aprovada dos testes automatizados e encerramento normal do menu da versão otimizada. Não se atribuem ao grupo falhas históricas específicas que não estejam registradas; as dificuldades descritas nesta seção correspondem aos pontos de implementação e integração efetivamente cobertos pelos testes.')
H('3.3 Experimentos e reprodutibilidade',2)
para('Os experimentos foram executados pelos scripts versionados em experimentos/: testes.py, teste_equivalencia.py e benchmark.py. O benchmark utiliza semente fixa 20261127 e 100, 1.000 e 10.000 registros, nos cenários aleatório, crescente e decrescente. As duas versões recebem a mesma massa de dados; cada medição é repetida cinco vezes. O tempo é medido com time.perf_counter (Python Software Foundation, 2026), e os resultados são registrados em resultados.csv. São avaliadas inserção e remoção em amostras de 100 operações, 100 buscas existentes e 100 inexistentes, listagem ordenada e reconstrução da fila. A ordenação é medida no cenário aleatório. Cerca de 10% dos produtos são elegíveis para a fila. O ambiente registrado é AMD EPYC 9V74, aproximadamente 5,8 GiB de memória, Linux x86_64 e Python 3.13.5. A execução dos testes automatizados, do teste de equivalência e da validação adicional da AVL está documentada em resultado_validacao.txt; os comandos de reprodução são apresentados no README do repositório.')

H('4. Resultados e Discussões')
para('As tabelas a seguir reproduzem as medições registradas no relatório recebido. O ganho é calculado como tempo da versão base dividido pelo tempo da versão otimizada; valores acima de 1 indicam vantagem da versão otimizada. A variação percentual é (otimizada − base) / base × 100.')
caption('Tabela 1. Tempos médios das operações principais no cenário aleatório.')
data=[['Operação','n','Base (ms)','Otim. (ms)','Ganho (×)','Var.'],
['Busca existente','100','0,116','0,056','2,06','−51,5%'],['Busca existente','1.000','1,314','0,099','13,32','−92,5%'],['Busca existente','10.000','14,707','0,153','96,15','−99,0%'],
['Busca inexistente','100','0,219','0,074','2,97','−66,3%'],['Busca inexistente','1.000','2,497','0,087','28,60','−96,5%'],['Busca inexistente','10.000','32,836','0,122','268,67','−99,6%'],
['Listagem ordenada','100','0,271','0,129','2,10','−52,3%'],['Listagem ordenada','1.000','28,308','2,017','14,04','−92,9%'],['Listagem ordenada','10.000','3.950,612','27,540','143,45','−99,3%']]
table(data,[3.4*cm,1.1*cm,1.6*cm,1.7*cm,1.45*cm,1.3*cm],7.7)
para('Na busca, o ganho aumenta com o volume porque a lista precisa percorrer registros até encontrar a chave ou concluir que ela não existe, enquanto a AVL descarta um dos lados da árvore a cada nível. Na listagem ordenada, o Merge Sort reduz o crescimento quadrático do Selection Sort para O(n log n).')
caption('Tabela 2. Tempos médios de inserção, remoção e reconstrução da fila no cenário aleatório.')
data=[['Operação','n','Base (ms)','Otim. (ms)','Ganho (×)','Var.'],
['Inserção (100)','100','0,116','0,337','0,34','+190,4%'],['Inserção (100)','1.000','2,466','0,582','4,23','−76,4%'],['Inserção (100)','10.000','30,069','0,844','35,63','−97,2%'],
['Remoção (100)','100','0,017','0,203','0,08','+1.085,7%'],['Remoção (100)','1.000','1,803','0,429','4,21','−76,2%'],['Remoção (100)','10.000','25,263','0,621','40,69','−97,5%'],
['Reconstrução fila','100','0,016','0,036','0,44','+129,4%'],['Reconstrução fila','1.000','0,481','0,509','0,95','+5,7%'],['Reconstrução fila','10.000','27,525','6,351','4,33','−76,9%']]
table(data,[3.4*cm,1.1*cm,1.6*cm,1.7*cm,1.45*cm,1.3*cm],7.7)
para('Em conjuntos pequenos, a AVL e o heap podem ser mais lentos devido ao custo constante de chamadas, comparações, alocação e balanceamento. A partir de 1.000 registros, as operações amostradas de inserção e remoção já mostram vantagem da árvore. A fila apresenta ganho mais claro em 10.000 registros, quando cerca de 1.000 produtos são elegíveis.')
caption('Tabela 3. Comparações para n = 10.000 no cenário aleatório.')
data=[['Operação','Base','Otimizada','Redução'],['Busca existente (100 consultas)','495.100','1.243','99,75%'],['Busca inexistente (100 consultas)','1.000.000','1.300','99,87%'],['Listagem ordenada','49.995.000','120.264','99,76%'],['Fila de prioridade','499.500','2.267','99,55%']]
table(data,[5.0*cm,2.0*cm,2.0*cm,2.0*cm],8.2)
para('Na busca inexistente, a lista faz 100 × 10.000 comparações, enquanto a AVL realiza cerca de 1.300. Na ordenação, o Selection Sort faz 49.995.000 comparações e o Merge Sort registra 120.264. Na fila, a ordenação quadrática de aproximadamente 1.000 itens é substituída por inserções no heap.')
caption('Tabela 4. Tempos médios nos cenários ordenado e inverso, n = 10.000.')
data=[['Operação','Cenário','Base (ms)','Otim. (ms)','Ganho (×)'],
['Inserção (100)','Ordenado','28,526','0,797','35,81'],['Inserção (100)','Inverso','27,121','0,768','35,30'],['Busca existente','Ordenado','16,192','0,391','41,46'],['Busca existente','Inverso','14,466','0,290','49,95'],['Busca inexistente','Ordenado','36,189','0,153','235,88'],['Busca inexistente','Inverso','29,649','0,129','230,04'],['Remoção (100)','Ordenado','27,002','0,770','35,06'],['Remoção (100)','Inverso','25,880','0,707','36,59'],['Reconstrução fila','Ordenado','26,917','6,524','4,13'],['Reconstrução fila','Inverso','27,937','6,944','4,02']]
table(data,[3.5*cm,2.0*cm,1.8*cm,1.8*cm,1.8*cm],7.9)
para('Os cenários crescente e decrescente são importantes porque uma árvore binária sem balanceamento poderia degenerar em uma lista. A AVL manteve ganhos elevados, pois as rotações limitam a altura. A busca existente teve ganho menor que no cenário aleatório, mas o tempo otimizado permaneceu abaixo de 0,4 ms; diferenças nessa escala podem sofrer influência do ambiente virtualizado.')

# Charts

def chart(title, vals_base, vals_opt, labels, unit='ms'):
    d=Drawing(430,175)
    d.add(String(8,158,title,fontName=FB,fontSize=9))
    left,bottom,w,h=48,35,350,105
    maxv=max(max(vals_base),max(vals_opt))*1.12
    d.add(Line(left,bottom,left,bottom+h,strokeColor=black,strokeWidth=.7))
    d.add(Line(left,bottom,left+w,bottom,strokeColor=black,strokeWidth=.7))
    for i in range(5):
        y=bottom+i*h/4
        d.add(Line(left,y,left+w,y,strokeColor=colors.lightgrey,strokeWidth=.35))
        d.add(String(3,y-3,f'{maxv*i/4:.0f}',fontName=F,fontSize=7))
    n=len(labels); group=w/n
    for i,(b,o) in enumerate(zip(vals_base,vals_opt)):
        x=left+i*group+group*.22
        bh=h*b/maxv; oh=h*o/maxv
        d.add(Rect(x,bottom,group*.22,bh,fillColor=white,strokeColor=black,strokeWidth=.8))
        d.add(Rect(x+group*.25,bottom,group*.22,oh,fillColor=colors.lightgrey,strokeColor=black,strokeWidth=.8))
        d.add(String(x-2,bottom-13,labels[i],fontName=F,fontSize=7))
    d.add(Rect(270,146,9,7,fillColor=white,strokeColor=black)); d.add(String(282,146,'Base',fontName=F,fontSize=7))
    d.add(Rect(325,146,9,7,fillColor=colors.lightgrey,strokeColor=black)); d.add(String(337,146,'Otimizada',fontName=F,fontSize=7))
    return d

H('4.1 Evidência gráfica do crescimento',2)
para('As figuras sintetizam as medições do cenário aleatório e permitem observar como a diferença entre as versões aumenta com o tamanho da entrada.')
story.append(chart('Tempo de listagem ordenada', [0.271,28.308,3950.612],[0.129,2.017,27.540],['100','1k','10k']))
caption('Figura 1. Comparação do tempo de listagem ordenada por estoque (escala linear).')
story.append(chart('Tempo de busca por registro inexistente',[0.219,2.497,32.836],[0.074,0.087,0.122],['100','1k','10k']))
caption('Figura 2. Comparação do tempo de busca inexistente (escala linear).')
story.append(chart('Tempo de reconstrução da fila de prioridade',[0.016,0.481,27.525],[0.036,0.509,6.351],['100','1k','10k']))
caption('Figura 3. Comparação do tempo de reconstrução da fila (escala linear).')

H('4.2 Discussão individual das otimizações',2)
para('<b>Árvore AVL.</b> O cadastro principal passou de lista para AVL manual, incluindo inserção, busca, remoção, atualização de altura, fator de balanceamento e rotações simples e duplas. A mudança foi motivada pela busca linear O(n) da lista. Para 10.000 registros, 100 buscas inexistentes caíram de 32,836 ms para 0,122 ms; 100 remoções caíram de 25,263 ms para 0,621 ms. O custo é maior complexidade de implementação e armazenamento de ponteiros e alturas; em n = 100, inserção e remoção foram mais lentas.')
para('<b>Merge Sort.</b> O relatório real de produtos por estoque passou a ordenar com Merge Sort manual. O Selection Sort realiza O(n²) comparações; o Merge Sort divide e intercala em O(n log n). Para 10.000 produtos, o tempo caiu de 3.950,612 ms para 27,540 ms, ganho de 143,45 vezes. O custo é memória auxiliar O(n) e recursão.')
para('<b>Heap binário.</b> A fila passou a ser um heap máximo manual, com subida na inserção e descida na remoção. A versão base reordenava k itens com Selection Sort, custo O(k²). Com aproximadamente 1.000 itens elegíveis, a reconstrução caiu de 27,525 ms para 6,351 ms, ganho de 4,33 vezes. Para 100 produtos, o heap foi mais lento (0,036 ms contra 0,016 ms), devido ao custo constante da estrutura. A fila continua sendo reconstruída nos mesmos pontos de atualização do sistema, portanto o ganho medido se refere ao custo da reconstrução.')
H('4.3 Teoria, prática, custos e limitações',2)
para('Os resultados acompanham as classes de complexidade esperadas: buscas e remoções na AVL dependem da altura O(log n); o Merge Sort reduz o número de comparações de quadrático para n log n; e o heap evita reordenar integralmente a fila por Selection Sort. Os tempos não coincidem exatamente com as curvas teóricas porque incluem alocação de objetos, chamadas de função, recursão, cópias e custo do interpretador.')
para('Nem todas as operações melhoraram em todos os volumes. Para 100 registros, inserção e remoção foram mais rápidas na lista; a reconstrução da fila também foi mais rápida na versão base. A lista possui operações simples e baixo custo constante, enquanto a AVL armazena alturas e executa comparações e rotações, e o heap mantém sua propriedade a cada operação. Esses custos adicionais só são compensados quando o volume cresce.')
para('A massa de dados para a fila foi construída com cerca de 10% de produtos elegíveis. O relatório de ordenação foi medido no cenário aleatório porque o Selection Sort realiza o mesmo número de comparações para qualquer ordem inicial. Buscas e remoções utilizaram amostras de 100 operações; portanto, seus tempos não representam uma varredura completa do cadastro. O ambiente virtualizado também limita a generalização dos tempos absolutos. Por fim, a ordem relativa de produtos com estoque ou prioridade iguais pode diferir entre versões: o Selection Sort da base não é estável, enquanto o Merge Sort e o heap da otimizada aplicam desempates determinísticos. A equivalência foi considerada pelo conteúdo, pelos valores e pelas prioridades, não pela posição relativa em empates.')

H('5. Conclusão')
para('O trabalho atingiu os objetivos de substituir o cadastro principal por uma AVL manual, disponibilizar as três travessias, aplicar Merge Sort a um relatório real e implementar uma otimização adicional por heap binário. As medições mostram ganhos expressivos em busca, ordenação e reconstrução da fila nos maiores volumes. Também evidenciam que estruturas mais sofisticadas não são necessariamente mais rápidas para conjuntos pequenos.')
para('As funcionalidades de produtos, fornecedores, movimentação de estoque, histórico reversível, fila e relatórios foram mantidas na versão otimizada. As verificações descritas cobrem rotações, remoções, busca, travessias, ordenação e prioridade. Como limitações, destacam-se o ambiente virtualizado, o tamanho das amostras de inserção, remoção e busca e o custo adicional de memória e manutenção das estruturas.')

H('6. Trabalhos Futuros')
para('(1) Uma tabela hash manual para consulta de fornecedores por código atacaria a busca linear O(n); o ganho esperado no caso médio seria próximo de O(1), validado com colisões e diferentes fatores de carga. (2) Índices secundários para estoque mínimo e nome de produto reduziriam a necessidade de percorrer todos os produtos em filtros específicos; a validação compararia o custo de atualização dos índices com o tempo das consultas. (3) Uma árvore B ou B+ persistida em disco seria adequada a cadastros muito maiores que a memória disponível; o ganho seria avaliado por leituras e escritas de páginas e tempo de consulta.')

H('Referências')
refs=[
'ADELSON-VELSKY, G. M.; LANDIS, E. M. An algorithm for the organization of information. <i>Doklady Akademii Nauk SSSR</i>, v. 146, p. 263–266, 1962. (Tradução: <i>Soviet Mathematics Doklady</i>, v. 3, p. 1259–1263.)',
'ANDRADE, J. C. AED — Tema 6: Algoritmos de Ordenação — Parte 2. Material de aula. UNIFAN — Centro Universitário Nobre, 2026a.',
'ANDRADE, J. C. AED — Tema 7: Introdução a Árvores. Material de aula. UNIFAN — Centro Universitário Nobre, 2026b.',
'ANDRADE, J. C. AED — Tema 8: Árvores AVL — Revisado. Material de aula. UNIFAN — Centro Universitário Nobre, 2026c.',
'CORMEN, T. H. et al. <i>Introduction to Algorithms</i>. 4. ed. Cambridge: MIT Press, 2022.',
'GOODRICH, M. T.; TAMASSIA, R.; GOLDWASSER, M. H. <i>Data Structures and Algorithms in Python</i>. Hoboken: Wiley, 2013.',
'PYTHON SOFTWARE FOUNDATION. <i>time — Time access and conversions: perf_counter</i>. Python 3 Documentation, 2026. Disponível em: https://docs.python.org/3/library/time.html. Acesso em: 27 nov. 2026.',
'WILLIAMS, J. W. J. Algorithm 232: Heapsort. <i>Communications of the ACM</i>, v. 7, n. 6, p. 347–348, 1964.'
]
for r in refs: P(r,'RefSBC')

# Build PDF

doc.build(story)
print(OUT)
print('bytes',os.path.getsize(OUT))
