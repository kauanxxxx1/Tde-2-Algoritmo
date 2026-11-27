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

from pathlib import Path
import csv
ROOT = Path(__file__).resolve().parent
OUT = str(ROOT / 'relatorio_tecnico.pdf')
CSV = ROOT / 'experimentos' / 'resultados.csv'
if not CSV.exists(): CSV = ROOT / 'resultados(1).csv'
with CSV.open(encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))
idx = {(int(r['registros']),r['cenario'],r['operacao'],r['versao']):r for r in rows}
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

# Formatação ajustada conforme o guia SBC fornecido pelo professor.
# O guia recebido é um PDF de instruções; por isso, este gerador aplica seus
# parâmetros com ReportLab, mas não substitui o preenchimento do template editável.
doc=SimpleDocTemplate(OUT,pagesize=PAGE,rightMargin=3*cm,leftMargin=3*cm,
                      topMargin=3.5*cm,bottomMargin=2.5*cm,
                      title='Evolução e otimização de um ERP de varejo com árvore AVL, Merge Sort e heap binário',
                      author='Gabriel Santos Silva, Kauan dos Reis Moreira, Leonardo Maltez')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleSBC',fontName=FB,fontSize=16,leading=19,alignment=TA_CENTER,spaceBefore=12,spaceAfter=12))
styles.add(ParagraphStyle(name='Authors',fontName=FB,fontSize=12,leading=15,alignment=TA_CENTER,spaceAfter=4))
styles.add(ParagraphStyle(name='Affil',fontName=F,fontSize=12,leading=14,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name='EmailSBC',fontName='Courier',fontSize=10,leading=12,alignment=TA_CENTER,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='BodySBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,firstLineIndent=1.27*cm,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='BodyFirstSBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,firstLineIndent=0,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='AbstractSBC',fontName=F,fontSize=12,leading=14,alignment=TA_JUSTIFY,leftIndent=0.8*cm,rightIndent=0.8*cm,spaceBefore=3,spaceAfter=5))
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
P('Gabriel Santos Silva, Kauan dos Reis Moreira, Leonardo Maltez','Authors')
P('UNIFAN — Centro Universitário Nobre<br/>Algoritmos e Estruturas de Dados — 2026.2','Affil')
P('kauancaco10@gmail.com; zgabriel049@gmail.com; mwseradep@gmail.com','EmailSBC')
P('<b>Abstract.</b> This paper reports the evolution of a retail ERP system developed in Part 1. The product list was replaced by a manually implemented AVL tree, the stock report now uses Merge Sort, and the replenishment queue uses a binary max-heap. The baseline and optimized versions were compared with three dataset sizes, fixed input generation, five repetitions, and operation counts. For 10,000 records, unsuccessful searches became 268.67 times faster and ordered listing became 143.45 times faster. Queue reconstruction achieved a 4.33× speedup. The results also show that sophisticated structures can be slower on small datasets.','AbstractSBC')
P('<b>Keywords—</b> AVL tree, Merge Sort, binary heap, algorithm analysis.','AbstractSBC')
P('<b>Resumo.</b> Este trabalho apresenta a evolução de um ERP de varejo desenvolvido na Parte 1. A lista de produtos foi substituída por uma árvore AVL implementada manualmente, o relatório de estoque passou a utilizar Merge Sort e a fila de reposição foi implementada com heap máximo binário. As versões base e otimizada foram comparadas em três volumes, com geração reprodutível de dados, cinco repetições e contagem de operações. Para 10.000 registros, buscas inexistentes ficaram 268,67 vezes mais rápidas e a listagem ordenada, 143,45 vezes mais rápida. A reconstrução da fila apresentou ganho de 4,33 vezes. Os resultados também mostram que estruturas mais sofisticadas podem ser menos vantajosas em conjuntos pequenos.','AbstractSBC')
P('<b>Palavras-chave—</b> árvore AVL, Merge Sort, heap binário, análise de algoritmos.','AbstractSBC')

H('1. Introdução')
para('O sistema desenvolvido na Parte 1 representa um ERP simplificado para uma loja varejista. Ele mantém cadastros de produtos e fornecedores, movimentações de estoque, histórico reversível por pilha, fila de prioridade para reposição e relatórios. Na versão original, os produtos eram armazenados em uma lista, a busca era sequencial e o relatório de estoque utilizava Selection Sort. Essas escolhas são simples e adequadas a volumes pequenos, mas seu custo cresce à medida que o cadastro aumenta.')
para('O objetivo desta etapa foi evoluir o ERP sem retirar suas funcionalidades, substituindo a estrutura principal por uma árvore balanceada e melhorando a ordenação e a fila de prioridade. Foram implementadas inserção, busca, remoção, balanceamento e rotações AVL; travessias em ordem, pré-ordem e pós-ordem; Merge Sort aplicado ao relatório real de estoque; e heap binário para a fila de reposição. Também foram medidos tempos e comparações em condições controladas para verificar o impacto das alterações.')
para('A eficiência algorítmica afeta o tempo de resposta, o uso de recursos e a capacidade de crescimento de um sistema. A análise assintótica permite estimar como o custo varia com o tamanho da entrada, embora fatores de implementação e constantes também influenciem os tempos observados [Cormen et al. 2022].')

para('A seção 2 apresenta a teoria; a seção 3 descreve a metodologia; a seção 4 discute os resultados; as seções 5 e 6 apresentam a conclusão e trabalhos futuros.')
H('2. Fundamentação Teórica')
H('2.1 Estruturas preservadas da Parte 1',2)
para('A versão base usa listas para produtos e fornecedores. Inserir ao final de uma lista dinâmica custa O(1) amortizado; buscar por código custa O(n); e remover custa O(n), pois é necessário localizar o registro e deslocar os seguintes [Goodrich et al. 2013]. Na versão otimizada, a lista de fornecedores foi mantida; a AVL substitui apenas o cadastro principal de produtos.')
para('O histórico é uma pilha com comportamento LIFO: registrar uma movimentação acrescenta um elemento ao topo e desfazer remove o último elemento, ambos em O(1) amortizado. A pilha foi preservada. Os dicionários continuam sendo apenas o formato dos registros, não substituindo as estruturas ou algoritmos implementados.')
H('2.2 Algoritmos da versão base',2)
para('<b>Busca sequencial.</b> Percorre os registros comparando o código de cada produto com a chave. O melhor caso é O(1), quando a chave está na primeira posição; o caso médio e o pior caso são O(n), inclusive quando a chave não existe.')
para('<b>Selection Sort.</b> Em cada posição, procura o menor elemento do trecho ainda não ordenado e o troca para a posição corrente. Realiza n(n−1)/2 comparações, portanto é O(n²) nos casos melhor, médio e pior. Não é estável [Goodrich et al. 2013].')
para('<b>Fila de prioridade da base.</b> Os produtos com estoque menor ou igual ao mínimo recebem prioridade 3 (estoque zerado), 2 (abaixo do mínimo) ou 1 (igual ao mínimo). A lista é reordenada por Selection Sort, com custo O(k²), e o atendimento remove o primeiro item, operação que desloca os demais e custa O(k).')
H('2.3 Árvore binária de busca AVL',2)
para('A AVL é uma árvore binária de busca auto-balanceável: chaves menores ficam à esquerda e maiores à direita. O fator de balanceamento é a altura esquerda menos a altura direita e deve permanecer entre −1 e +1. Rotações restauram essa condição após inserções ou remoções [Adelson-Velsky e Landis 1962; Andrade 2026b, 2026c]. Cada nó guarda o produto, os filhos e a altura.')
para('Na busca, compara-se a chave com o nó atual e segue-se para um dos filhos até encontrar a chave ou atingir um nó nulo. Na inserção, cria-se o nó na posição vazia e, no retorno da recursão, atualizam-se alturas e fatores. Na remoção, tratam-se folha, nó com um filho e nó com dois filhos; neste último caso, o sucessor em ordem substitui o nó removido. As quatro rotações possíveis são simples à direita, simples à esquerda, esquerda-direita e direita-esquerda. Cada rotação custa O(1); como a altura da AVL é O(log n), busca, inserção e remoção têm pior caso O(log n).')
H('2.4 Travessias',2)
para('Em ordem visita esquerda, nó e direita e produz chaves crescentes; pré-ordem visita o nó antes dos filhos, mostrando a hierarquia a partir da raiz; pós-ordem visita os filhos antes do nó. Cada travessia visita os n nós e custa O(n).')
H('2.5 Merge Sort',2)
para('O Merge Sort usa divisão e conquista: divide a sequência ao meio, ordena recursivamente as metades e intercala os resultados comparando os primeiros elementos disponíveis. O caso base é uma sequência com zero ou um elemento. Ao escolher o elemento da esquerda nos empates (comparação com ≤), o algoritmo é estável. Seu custo é O(n log n) nos casos melhor, médio e pior, com memória auxiliar O(n) [Cormen et al. 2022; Andrade 2026a]. No ERP, substitui o Selection Sort no relatório de produtos por estoque.')
H('2.6 Heap binário e fila de prioridade',2)
para('A fila de prioridade retira sempre o elemento de maior prioridade. O heap máximo é uma árvore binária completa armazenada em vetor, em que o pai tem prioridade não inferior à dos filhos. Para o índice i, o pai está em (i−1)//2 e os filhos em 2i+1 e 2i+2. Consultar o máximo custa O(1); inserir e remover a raiz custam O(log k), pois o elemento sobe ou desce pela altura do heap. Construir a fila por k inserções custa O(k log k) [Williams 1964; Cormen et al. 2022]. Na implementação, prioridades iguais são desempatadas pela ordem de chegada, garantindo saída determinística.')

H('3. Metodologia')
H('3.1 Preservação da versão base e preparação',2)
para('Antes das alterações, o código da Parte 1 foi mantido separado em versao_base/main.py, sem mudança de lógica, e seu hash SHA-256 foi registrado no projeto. A base utiliza lista de produtos, busca sequencial, Selection Sort no relatório de estoque e na fila de reposição; a pilha do histórico e a lista de fornecedores foram preservadas. Nenhum erro que exigisse correção antes das medições foi registrado na Parte 1. O hash do arquivo original coincide com o hash da base congelada. Manter as versões em diretórios distintos evita que a otimização altere a referência de comparação. O repositório informado pelo grupo é <link href="https://github.com/kauanxxxx1/Tde-2-Algoritmo" color="black">https://github.com/kauanxxxx1/Tde-2-Algoritmo</link>.')
H('3.2 Etapas de evolução: decisões, dificuldades, soluções e validação',2)
H('3.2.1 Cadastro e AVL',2)
para('Após congelar e medir a base, o cadastro passou a usar ArvoreAVL. O desafio foi preservar os vínculos e alturas durante as rotações: atualizam-se primeiro os filhos, depois a altura do nó que desce e a do novo topo. Na remoção com dois filhos, utiliza-se o sucessor em ordem. O método validar() verifica chaves, alturas, quantidade e balanceamento; os testes cobrem as quatro rotações, duplicatas e remoções.')
H('3.2.2 Travessias e ordenação',2)
para('As travessias foram implementadas separadamente para evitar trocar a ordem das visitas. O teste confere a sequência crescente em ordem e a quantidade de elementos nas outras duas. O Merge Sort substitui o Selection Sort no relatório por estoque; a intercalação usa dois índices e copia os elementos restantes, evitando perdas. O teste verifica a ordem crescente com estoques repetidos.')
H('3.2.3 Otimização adicional: heap binário',2)
para('Com 10.000 registros aleatórios, a base gastou 27,525 ms na reconstrução da fila e 3.950,612 ms na listagem ordenada. O heap foi escolhido para reduzir o custo da fila. A dificuldade é preservar a propriedade de máximo: na inserção o item sobe e na remoção a raiz é substituída pelo último item, que desce pelo maior filho. Os testes verificam prioridades e remoção sucessiva.')
H('3.2.4 Integração e validação',2)
para('As funções de consulta, remoção, relatórios e fila passaram a acessar a AVL; fornecedores e pilha foram preservados. O teste de equivalência usa 500 produtos e compara busca, registros, ordenação, prioridades e remoções. Empates podem mudar de posição sem alterar o conteúdo. A validação registrada inclui compilação, 3.000 inserções e remoções aleatórias na AVL e encerramento normal do menu.')
H('3.2.5 Pseudocódigo dos algoritmos',2)
P('AVL: buscar(chave): enquanto nó existir, retornar produto se igual; senão seguir filho esquerdo se menor, direito se maior. Inserir: criar nó na posição vazia; rejeitar duplicata; atualizar altura e balancear no retorno. Remover: localizar chave; substituir por filho único ou sucessor se houver dois filhos; balancear no retorno. Balancear: fator acima de 1 ou abaixo de −1 exige rotação simples ou dupla conforme fator do filho.','CodeSBC')
P('Travessias: se nó nulo, retornar; em ordem: esquerda, nó, direita; pré-ordem: nó, esquerda, direita; pós-ordem: esquerda, direita, nó.','CodeSBC')
P('Merge Sort: se tamanho ≤ 1, retornar lista; dividir ao meio; ordenar metades recursivamente; intercalar pelo menor estoque, escolhendo a esquerda em empate; copiar sobras. Heap: inserir no fim e subir enquanto maior que o pai; remover raiz, mover último item para a raiz e descer pelo maior filho até restaurar a ordem.','CodeSBC')
H('3.3 Experimentos e reprodutibilidade',2)
para('Os experimentos foram executados pelos scripts versionados em experimentos/: testes.py, teste_equivalencia.py e benchmark.py. O benchmark utiliza semente fixa 20261127 e 100, 1.000 e 10.000 registros, nos cenários aleatório, crescente e decrescente. As duas versões recebem a mesma massa de dados; cada medição é repetida cinco vezes. O tempo é medido com time.perf_counter [Python Software Foundation 2026], e os resultados são registrados em resultados.csv. São avaliadas inserção e remoção em amostras de 100 operações, 100 buscas existentes e 100 inexistentes, listagem ordenada e reconstrução da fila. A ordenação é medida no cenário aleatório. Cerca de 10% dos produtos são elegíveis para a fila. O ambiente registrado é AMD EPYC 9V74, aproximadamente 5,8 GiB de memória, Linux x86_64 e Python 3.13.5. A execução dos testes automatizados, do teste de equivalência e da validação adicional da AVL está documentada em resultado_validacao.txt; para reproduzir, executar python experimentos/testes.py, python experimentos/teste_equivalencia.py e python experimentos/benchmark.py na raiz do repositório.')

OPS = {'Busca existente': 'busca_existente', 'Busca inexistente': 'busca_inexistente', 'Listagem ordenada': 'listagem_ordenada', 'Inserção (100)': 'insercao_amostra_100', 'Remoção (100)': 'remocao_amostra_100', 'Reconstrução fila': 'fila_prioridade_reconstrucao'}
def timing(labels, cases):
    out = [['Operação','n / cenário','Base: média ± DP','Otim.: média ± DP','Ganho','Var. %']]
    fmt = lambda x: f'{x:.3f}'.replace('.', ',')
    for label in labels:
        for n, scenario in cases:
            op = OPS[label]
            b,o = [idx[n,scenario,op,v] for v in ('base','otimizada')]
            bm,om = float(b['media_ms']),float(o['media_ms'])
            out.append([label, str(n) if scenario=='aleatorio' else scenario, fmt(bm)+' ± '+fmt(float(b['desvio_padrao_ms'])),fmt(om)+' ± '+fmt(float(o['desvio_padrao_ms'])),fmt(bm/om),f'{(om/bm-1)*100:.1f}'.replace('.',',')])
    table(out,[3.0*cm,1.45*cm,3.1*cm,3.1*cm,1.35*cm,1.3*cm],7.6)
H('4. Resultados e Discussões')
para('Evidência de execução dos testes nos arquivos fornecidos (reexecutados na revisão):')
P('$ python experimentos/testes.py<br/>Todos os testes automatizados passaram.<br/>$ python experimentos/teste_equivalencia.py<br/>Equivalência aprovada: busca, registros, ordenação por estoque, fila e remoção.', 'CodeSBC')
para('As tabelas apresentam as medições de resultados.csv. O ganho é calculado como tempo da versão base dividido pelo tempo da versão otimizada; valores acima de 1 indicam vantagem da versão otimizada. DP indica desvio padrão; tempos em ms. A variação percentual é (otimizada − base) / base × 100.')
caption('Tabela 1. Tempos médios das operações principais no cenário aleatório.')
timing(['Busca existente', 'Busca inexistente', 'Listagem ordenada'], [(100, 'aleatorio'), (1000, 'aleatorio'), (10000, 'aleatorio')])
para('Na busca, o ganho aumenta com o volume porque a lista precisa percorrer registros até encontrar a chave ou concluir que ela não existe, enquanto a AVL descarta um dos lados da árvore a cada nível. Na listagem ordenada, o Merge Sort reduz o crescimento quadrático do Selection Sort para O(n log n).')
caption('Tabela 2. Tempos médios de inserção, remoção e reconstrução da fila no cenário aleatório.')
timing(['Inserção (100)', 'Remoção (100)', 'Reconstrução fila'], [(100, 'aleatorio'), (1000, 'aleatorio'), (10000, 'aleatorio')])
para('Em conjuntos pequenos, a AVL e o heap podem ser mais lentos devido ao custo constante de chamadas, comparações, alocação e balanceamento. A partir de 1.000 registros, as operações amostradas de inserção e remoção já mostram vantagem da árvore. A fila apresenta ganho mais claro em 10.000 registros, quando cerca de 1.000 produtos são elegíveis.')
caption('Tabela 3. Comparações para n = 10.000 no cenário aleatório.')
data=[['Operação','Base','Otimizada','Redução'],['Busca existente (100 consultas)','495.100','1.243','99,75%'],['Busca inexistente (100 consultas)','1.000.000','1.300','99,87%'],['Listagem ordenada','49.995.000','120.264','99,76%'],['Fila de prioridade','499.500','2.267','99,55%']]
table(data,[5.0*cm,2.0*cm,2.0*cm,2.0*cm],8.2)
para('Na busca inexistente, a lista faz 100 × 10.000 comparações, enquanto a AVL realiza cerca de 1.300. Na ordenação, o Selection Sort faz 49.995.000 comparações e o Merge Sort registra 120.264. Na fila, a ordenação quadrática de aproximadamente 1.000 itens é substituída por inserções no heap.')
caption('Tabela 4. Tempos médios nos cenários ordenado e inverso, n = 10.000.')
timing(['Inserção (100)', 'Busca existente', 'Busca inexistente', 'Remoção (100)', 'Reconstrução fila'], [(10000, 'ordenado'), (10000, 'inverso')])
para('Os cenários crescente e decrescente são importantes porque uma árvore binária sem balanceamento poderia degenerar em uma lista. A AVL manteve ganhos elevados, pois as rotações limitam a altura. A busca existente teve ganho menor que no cenário aleatório, mas o tempo otimizado permaneceu abaixo de 0,4 ms; diferenças nessa escala podem sofrer influência do ambiente virtualizado.')

H('4.1 Evidência gráfica do crescimento',2)
para('As Figuras 1 a 3 apresentam os tempos do cenário aleatório em escala logarítmica nos dois eixos, evidenciando as diferenças de crescimento.')
for i, name, desc in [(1,'fig_lista.png','Listagem ordenada por estoque'),(2,'fig_busca.png','Busca inexistente'),(3,'fig_heap.png','Reconstrução da fila')]:
    story.append(KeepTogether([Image(str(ROOT/name),width=13.5*cm,height=13.5*cm*503/1152),Paragraph(f'Figura {i}. {desc} (escala logarítmica).',styles['CaptionSBC'])]))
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
para('As funcionalidades de produtos, fornecedores, movimentação de estoque, histórico reversível, fila e relatórios foram mantidas na versão otimizada. As verificações cobrem rotações, remoções, busca, travessias, ordenação e prioridade, enquanto o teste de equivalência compara as duas versões sobre a mesma massa de dados. Os resultados devem ser interpretados considerando as condições do experimento: execução em ambiente virtualizado, três tamanhos de entrada, cinco repetições por medição e amostras de 100 operações para busca, inserção e remoção. Estudos futuros podem ampliar os volumes, repetir os testes em máquinas físicas distintas e incluir métricas de memória para avaliar a generalização dos ganhos observados.')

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
