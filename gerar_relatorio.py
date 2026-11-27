from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

import csv

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'relatorio_tecnico.pdf'
CSV = ROOT / 'experimentos' / 'resultados.csv'
with CSV.open(encoding='utf-8', newline='') as arquivo_csv:
    DADOS = {
        (r['registros'], r['cenario'], r['operacao'], r['versao']): r
        for r in csv.DictReader(arquivo_csv)
    }

def media(n, op, ver, cen='aleatorio'):
    return float(DADOS[(str(n), cen, op, ver)]['media_ms'])

def comps(n, op, ver, cen='aleatorio'):
    return float(DADOS[(str(n), cen, op, ver)]['comparacoes'])

def linha_tabela(rotulo, op, n, cen='aleatorio', com_cenario=False):
    b, o = media(n, op, 'base', cen), media(n, op, 'otimizada', cen)
    cols = (
        [rotulo, str(n)]
        + ([cen] if com_cenario else [])
        + [f'{b:.3f}', f'{o:.3f}', f'{b/o:.2f}', f'{(o-b)/b*100:+.1f}%']
    )
    return cols

EMAILS = 'kauancaco10@gmail.com; zgabriel049@gmail.com; mwseradep@gmail.com'
REPO = 'https://github.com/kauanxxxx1/Tde-2-Algoritmo'

styles = getSampleStyleSheet()
def S(name, **kw): styles.add(ParagraphStyle(name=name, **kw))
S(
    'TituloSBC', parent=styles['Title'], fontName='Times-Bold',
    fontSize=16, leading=19, alignment=TA_CENTER, spaceAfter=10,
)
S('Autores', fontName='Times-Roman', fontSize=10.5, leading=13, alignment=TA_CENTER, spaceAfter=3)
S(
    'Secao', fontName='Times-Bold', fontSize=13, leading=16,
    alignment=TA_LEFT, spaceBefore=7, spaceAfter=5, keepWithNext=True,
)
S(
    'Subsecao', fontName='Times-Bold', fontSize=12, leading=14,
    alignment=TA_LEFT, spaceBefore=6, spaceAfter=4, keepWithNext=True,
)
S('CorpoSBC', fontName='Times-Roman', fontSize=12, leading=14.3, alignment=TA_JUSTIFY, spaceAfter=6)
S('ResumoSBC', fontName='Times-Roman', fontSize=10.5, leading=12.2, alignment=TA_JUSTIFY, spaceAfter=5)
S(
    'Legenda', fontName='Times-Roman', fontSize=9, leading=10.5,
    alignment=TA_LEFT, spaceBefore=3, spaceAfter=4, keepWithNext=True,
)
S('Nota', fontName='Times-Italic', fontSize=9.5, leading=11, alignment=TA_JUSTIFY, spaceAfter=5)
S('Referencias', fontName='Times-Roman', fontSize=10.5, leading=12.5, alignment=TA_LEFT, spaceAfter=6)

def P(s):
    return Paragraph(s, styles['CorpoSBC'])

def H(s):
    return Paragraph(s, styles['Secao'])

def SH(s):
    return Paragraph(s, styles['Subsecao'])

def C(s):
    return f'<font name="Courier" size="10.5">{s}</font>'

def make_table(data, widths):
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Times-Roman'), ('FONTSIZE', (0,0), (-1,-1), 8),
        ('LEADING', (0,0), (-1,-1), 9), ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.35, colors.black),
        ('LEFTPADDING', (0,0), (-1,-1), 4), ('RIGHTPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 3), ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'), ('ALIGN', (1,0), (-1,-1), 'CENTER')]))
    return t

HDR = ['Operação','Registros','Base (ms)','Otimizada (ms)','Ganho (x)','Variação (%)']
T1 = [HDR] + [
    linha_tabela(rotulo, operacao, n)
    for rotulo, operacao in [
        ('Busca existente', 'busca_existente'),
        ('Busca inexistente', 'busca_inexistente'),
        ('Listagem ordenada', 'listagem_ordenada'),
    ]
    for n in (100, 1000, 10000)
]
T2 = [HDR] + [
    linha_tabela(rotulo, operacao, n)
    for rotulo, operacao in [
        ('Inserção incremental (100)', 'insercao_amostra_100'),
        ('Remoção (100)', 'remocao_amostra_100'),
        ('Reconstrução da fila', 'fila_prioridade_reconstrucao'),
    ]
    for n in (100, 1000, 10000)
]
def fmt_c(v): return f'{int(round(v)):,}'.replace(',', '.')
T3 = [['Operação','Base','Otimizada','Redução de comparações']]
for r, op in [
    ('Busca existente (100 consultas)', 'busca_existente'),
    ('Busca inexistente (100 consultas)', 'busca_inexistente'),
    ('Listagem ordenada', 'listagem_ordenada'),
    ('Fila de prioridade', 'fila_prioridade_reconstrucao'),
]:
    b, o = comps(10000, op, 'base'), comps(10000, op, 'otimizada')
    T3.append([r, fmt_c(b), fmt_c(o), f'{(1-o/b)*100:.2f}%'])
HDR4 = ['Operação','Registros','Cenário','Base (ms)','Otimizada (ms)','Ganho (x)','Variação (%)']
T4 = [HDR4] + [
    linha_tabela(rotulo, operacao, 10000, cenario, True)
    for rotulo, operacao in [
        ('Inserção (100)', 'insercao_amostra_100'),
        ('Busca existente', 'busca_existente'),
        ('Busca inexistente', 'busca_inexistente'),
        ('Remoção (100)', 'remocao_amostra_100'),
        ('Reconstrução da fila', 'fila_prioridade_reconstrucao'),
    ]
    for cenario in ('ordenado', 'inverso')
]

story = []
A = story.append
A(Paragraph('Evolução e otimização de um ERP de varejo com árvore AVL, Merge Sort e heap binário', styles['TituloSBC']))
A(Paragraph('Gabriel Santos Silva; Kauan dos Reis Moreira; Leonardo Maltez', styles['Autores']))
A(Paragraph('UNIFAN — Centro Universitário Nobre | Algoritmos e Estruturas de Dados — 2026.2', styles['Autores']))
A(Paragraph('E-mails: ' + EMAILS, styles['Autores']))
A(Spacer(1, 7))
A(Paragraph((
        '<b>Resumo.</b> Este trabalho apresenta a evolução de um ERP de varejo '
        'desenvolvido na Parte 1 da atividade. A lista principal de produtos foi '
        'substituída por uma árvore AVL manual, o relatório de estoque passou a '
        'utilizar Merge Sort e a fila de reposição foi implementada com heap binário. '
        'Foram comparadas as versões base e otimizada em três volumes, com cinco '
        'repetições e contagem de comparações. Para 10.000 registros, a busca de '
        'registros inexistentes ficou aproximadamente 268,67 vezes mais rápida e a '
        'listagem ordenada, 143,45 vezes mais rápida. A fila de prioridade apresentou '
        'ganho de 4,33 vezes nesse volume. Os resultados também mostram que estruturas '
        'com maior custo constante podem ser menos vantajosas em conjuntos pequenos.'
    ), styles['ResumoSBC']))
A(Paragraph((
        '<b>Abstract.</b> This paper presents the evolution of a retail ERP system '
        'developed in Part 1. The main product list was replaced with a manually '
        'implemented AVL tree, the stock report now uses Merge Sort, and the '
        'replenishment priority queue was implemented as a binary heap. The baseline '
        'and optimized versions were compared using three dataset sizes, five '
        'repetitions, and comparison counts. With 10,000 records, unsuccessful '
        'searches became approximately 268.67 times faster and ordered listing became '
        '143.45 times faster. Priority-queue reconstruction achieved a 4.33× speedup '
        'at this size. Results also show that higher constant costs can make the '
        'optimized structures less advantageous for small datasets.'
    ), styles['ResumoSBC']))

A(H('1. Introdução'))
A(P((
        'O sistema desenvolvido na Parte 1 representa um ERP simplificado para uma '
        'loja varejista. Ele mantém cadastros de produtos e fornecedores, '
        'movimentações de estoque, histórico reversível por pilha, fila de prioridade '
        'para reposição e relatórios. Na versão original, os produtos eram armazenados '
        'em uma lista, a busca era sequencial e o relatório de estoque utilizava '
        'Selection Sort. Essas escolhas são simples e adequadas a volumes pequenos, '
        'mas o custo cresce à medida que o cadastro aumenta.'
    )))
A(P((
        'O objetivo geral desta etapa foi evoluir o ERP sem retirar suas '
        'funcionalidades, substituindo a estrutura principal por uma árvore balanceada '
        'e melhorando a ordenação e a fila de prioridade. Como objetivos específicos, '
        'foram implementadas inserção, busca, remoção, balanceamento e rotações AVL; '
        'travessias em ordem, pré-ordem e pós-ordem; Merge Sort aplicado ao relatório '
        'real de estoque; e heap binário para a fila de reposição. Também foram '
        'medidos tempos e comparações em condições controladas, para verificar se cada '
        'alteração reduz o custo observado.'
    )))
A(P((
        'A eficiência algorítmica importa porque afeta o tempo de resposta, o uso de '
        'recursos e a capacidade de crescimento de um sistema. A análise assintótica '
        'permite estimar como o custo varia com o tamanho da entrada, embora fatores '
        'de implementação e constantes também influenciem os tempos observados (Cormen '
        'et al., 2022). O restante do texto apresenta a fundamentação teórica, a '
        'metodologia, os resultados e discussões, a conclusão e possíveis trabalhos '
        'futuros.'
    )))

A(H('2. Fundamentação Teórica'))
A(SH('2.1 Estruturas preservadas da Parte 1'))
A(P((
        'A versão base usa listas para produtos e fornecedores. Uma lista guarda os '
        'registros em sequência; inserir ao final custa O(1) amortizado, buscar por '
        'código custa O(n) e remover custa O(n), pois é preciso localizar o registro e '
        'deslocar os seguintes (Goodrich et al., 2013). Na versão otimizada, a lista '
        'de fornecedores foi mantida; a árvore substitui apenas o cadastro principal '
        'de produtos.'
    )))
A(P((
        'O histórico é uma pilha, com comportamento LIFO: registrar uma movimentação '
        'acrescenta no topo e desfazer remove somente o último elemento, ambos em O(1) '
        'amortizado. A pilha foi preservada. Dicionários continuam sendo apenas o '
        'formato dos registros, não substituindo as estruturas ou algoritmos '
        'implementados.'
    )))
A(SH('2.2 Algoritmos da versão base'))
A(P((
        '<b>Busca sequencial.</b> Percorre a lista da primeira à última posição '
        'comparando o código de cada registro com a chave; se encontra, devolve o '
        'registro, e se chega ao fim sem encontrar (ou a lista está vazia), indica que '
        'não existe. No melhor caso a chave está na primeira posição, O(1); no caso '
        'médio e no pior caso (último elemento ou chave inexistente) o custo é O(n).'
    )))
A(P((
        '<b>Selection Sort.</b> A cada passo i, procura o menor elemento entre as '
        'posições i e n−1 e o troca com o da posição i, de modo que o prefixo ordenado '
        'cresce a cada passo. Faz sempre n(n−1)/2 comparações e no máximo n−1 trocas; '
        'por isso é O(n²) no melhor, no médio e no pior caso. Ordena no próprio vetor, '
        'mas não é estável (Goodrich et al., 2013).'
    )))
A(P((
        '<b>Fila de prioridade da base.</b> Os produtos com estoque menor ou igual ao '
        'mínimo entram numa lista com prioridade 3 (estoque zerado), 2 (abaixo do '
        'mínimo) ou 1 (igual ao mínimo). A lista é reordenada por Selection Sort, com '
        'custo O(k²) para k itens, e o atendimento remove o primeiro item da lista, o '
        'que desloca os demais em O(k).'
    )))
A(SH('2.3 Árvore binária de busca AVL'))
A(P((
        'A AVL é uma árvore binária de busca auto-balanceável: chaves menores ficam à '
        'esquerda e maiores à direita. Seu fator de balanceamento é a altura esquerda '
        'menos a altura direita e deve ficar entre −1 e +1. Rotações restauram essa '
        'condição após inserção ou remoção (Adelson-Velsky e Landis, 1962; Andrade, '
        '2026b, 2026c).'
    )))
A(P((
        'Cada nó guarda o produto, os filhos e a altura. <b>Busca:</b> compara a chave '
        'com o nó atual e desce para a esquerda ou para a direita; o caso base é o nó '
        'nulo (não encontrado) ou a chave igual. No melhor caso a chave está na raiz, '
        'O(1); no médio e no pior caso o custo é a altura, O(log n). <b>Inserção:</b> '
        'desce como na busca, cria o nó na posição vazia e, no retorno da recursão, '
        'atualiza alturas e rebalanceia; exige no máximo uma rotação, simples ou '
        'dupla. <b>Remoção:</b> trata folha, nó com um filho e nó com dois filhos '
        '(neste último, substitui pelo sucessor em ordem) e pode exigir uma rotação '
        'por nível no caminho de volta, ainda O(log n).'
    )))
A(P((
        'Foram implementadas as rotações simples à direita e à esquerda e as duplas '
        'esquerda-direita e direita-esquerda; cada rotação custa O(1). O fator do nó '
        'indica o lado pesado e o fator do filho desse lado define se a rotação será '
        'simples ou dupla. Como a altura é O(log n), busca, inserção e remoção têm '
        'pior caso O(log n).'
    )))
A(SH('2.4 Travessias'))
A(P((
        'Em ordem visita esquerda, nó e direita e produz chaves crescentes; pré-ordem '
        'visita o nó antes dos filhos, mostrando a hierarquia a partir da raiz; '
        'pós-ordem visita os filhos antes do nó. O caso base é o nó nulo. Cada '
        'travessia visita os n nós e custa O(n) em qualquer caso. A listagem geral usa '
        'em ordem e o menu também oferece pré e pós-ordem.'
    )))
A(SH('2.5 Merge Sort'))
A(P((
        'O Merge Sort usa divisão e conquista: divide a sequência ao meio, ordena '
        'recursivamente as duas metades e intercala os resultados comparando o '
        'primeiro elemento de cada metade. O caso base é a sequência com zero ou um '
        'elemento. Se a intercalação toma o elemento da esquerda nos empates '
        '(comparação com ≤), o algoritmo é estável. Há cerca de log n níveis de '
        'divisão e cada nível faz O(n) trabalho de intercalação; por isso o custo é '
        'O(n log n) no melhor, no médio e no pior caso, com memória auxiliar O(n) '
        '(Cormen et al., 2022; Andrade, 2026a). No ERP, substitui o Selection Sort no '
        'relatório de produtos por estoque.'
    )))
A(SH('2.6 Heap binário e fila de prioridade'))
A(P((
        'A fila de prioridade retira sempre o elemento de maior prioridade. O heap '
        'máximo a implementa como árvore binária completa guardada em vetor, em que o '
        'pai tem prioridade não inferior à dos filhos; os índices são pai (i−1)//2 e '
        'filhos 2i+1 e 2i+2. Consultar o máximo é O(1). Inserir coloca o item no fim e '
        'o faz subir; remover troca a raiz pelo último item, retira-o e faz o novo '
        'topo descer. Ambas custam O(log k) para k itens (Williams, 1964; Cormen et '
        'al., 2022). Construir a fila por k inserções custa O(k log k). Na '
        'implementação do grupo, itens de mesma prioridade são desempatados pela ordem '
        'de chegada, o que torna a saída determinística.'
    )))

A(H('3. Metodologia'))
A(SH('3.1 Descrição da versão base'))
A(P(
    'Antes das alterações, o código da Parte 1 foi copiado integralmente para ' +
    C('versao_base/main.py') + ', sem modificações de lógica (o hash SHA-256 do arquivo está em ' +
    C('experimentos/hashes.txt') + '). A base usa lista de produtos, busca sequencial, ' +
    'Selection Sort no relatório de estoque e Selection Sort na fila de reposição; o histórico ' +
    'usa pilha e os fornecedores ficam em lista. As duas versões estão em pastas separadas ' +
    'do repositório ' + REPO + '.'
))
A(SH('3.2 Etapas de evolução'))
A(P((
        '(1) Medição inicial da versão base. (2) Criação do nó AVL, com altura e '
        'filhos, e das rotações e do balanceamento após inserção e remoção; testada '
        'com sequências crescentes, decrescentes e aleatórias, verificando a cada '
        'passo que o fator de balanceamento de todos os nós ficava entre −1 e +1. (3) '
        'Troca da lista de produtos pela AVL, com busca pela chave código; a iteração '
        'padrão passou a percorrer em ordem. (4) Implementação das três travessias, '
        'testadas sobre árvores pequenas com resultado esperado conhecido. (5) Merge '
        'Sort manual no relatório de produtos por estoque, testado com listas vazias, '
        'de um elemento, repetidas, ordenadas e inversas. (6) Heap máximo manual para '
        'a fila de reposição, testado contra a fila da base, comparando os mesmos '
        'produtos e prioridades. (7) Execução dos testes de equivalência entre as '
        'versões e das medições.'
    )))
A(P((
        'A otimização adicional foi motivada por um gargalo medido na base: o '
        'Selection Sort da fila, de custo O(k²), e o deslocamento ao remover o '
        'primeiro item. O heap realiza inserção e remoção em O(log k). A fila continua '
        'sendo reconstruída quando o estoque é atualizado, como na Parte 1, para '
        'manter o mesmo comportamento do sistema.'
    )))
A(SH('3.3 Experimentos e reprodutibilidade'))
A(P('O script ' + C('experimentos/benchmark.py') + (
        'gera dados com semente fixa 20261127 e volumes de 100, 1.000 e 10.000 '
        'registros, nos cenários aleatório, crescente e decrescente. As duas versões '
        'recebem exatamente os mesmos dados. Cada medição tem cinco repetições, com '
        'média e desvio padrão, e o tempo é obtido com '
    ) + C('time.perf_counter') + (
        '(Python Software Foundation, 2026). Inserção e remoção medem amostras de 100 '
        'operações: inserir 100 produtos em uma base com n−100 e remover 100 chaves '
        'distribuídas. As buscas usam 100 consultas existentes e 100 inexistentes. A '
        'ordenação é medida no cenário aleatório, pois o Selection Sort faz n(n−1)/2 '
        'comparações em qualquer ordem inicial. Cerca de 10% dos produtos são '
        'elegíveis para a fila, nas duas versões.'
    )))
A(P(
    'As métricas incluem tempo médio, desvio padrão e número de comparações; para o ' +
    'Selection Sort, as comparações são calculadas por n(n−1)/2. Para garantir que a ' +
    'versão otimizada produz os mesmos resultados da base, ' +
    C('experimentos/teste_equivalencia.py') + ' compara as saídas funcionais das duas versões, e ' +
    C('experimentos/testes.py') + ' verifica rotações, busca, duplicidade, remoções, integridade ' +
    'AVL, travessias, ordenação e heap. Para reproduzir: ' +
    C('python experimentos/testes.py') + ', ' + C('python experimentos/teste_equivalencia.py') +
    ' e ' + C('python experimentos/benchmark.py') + ', com Python 3.10 ou superior e sem ' +
    'dependências externas.'
))
A(Paragraph((
        'Ambiente: AMD EPYC 9V74 (ambiente virtualizado), aproximadamente 5,8 GiB de '
        'memória total visível, Linux x86_64 e Python 3.13.5. As medições das duas '
        'versões foram realizadas na mesma máquina e no mesmo ambiente.'
    ), styles['Nota']))

A(H('4. Resultados e Discussões'))
A(P((
        'A Tabela 1 compara as operações principais no cenário aleatório. Os tempos '
        'representam médias de cinco execuções. O ganho é calculado por tempo da '
        'versão base dividido pelo tempo da versão otimizada; valores acima de 1 '
        'indicam vantagem da versão otimizada. A variação percentual corresponde a '
        '(otimizada − base) / base × 100.'
    )))
A(Paragraph('<b>Tabela 1.</b> Tempos médios das operações principais no cenário aleatório.', styles['Legenda']))
A(make_table(T1, [95, 55, 65, 75, 55, 70]))
A(Spacer(1, 8))
A(P((
        'Na busca, o ganho aumenta com o volume, pois a lista exige percorrer '
        'registros até encontrar a chave ou concluir que ela não existe, enquanto a '
        'AVL descarta metade do espaço de busca a cada nível. Na listagem ordenada, o '
        'Merge Sort reduz o crescimento quadrático do Selection Sort para O(n log n).'
    )))
A(Paragraph(
    '<b>Tabela 2.</b> Tempos médios da inserção, remoção e reconstrução da fila no cenário aleatório.',
    styles['Legenda'],
))
A(make_table(T2, [95, 55, 65, 75, 55, 70]))
A(Spacer(1, 8))
A(P((
        'Em conjuntos pequenos, a AVL e o heap podem ser mais lentos devido ao custo '
        'de chamadas, comparações, recursão e balanceamento. A partir de 1.000 '
        'registros, as operações amostradas de inserção e remoção já mostram vantagem '
        'da árvore. A fila apresenta ganho mais claro em 10.000 registros, quando o '
        'número de itens elegíveis chega a aproximadamente 1.000.'
    )))
A(SH('4.1 Comparações e crescimento'))
A(P((
        'A Tabela 3 mostra a contagem de comparações para 10.000 registros no cenário '
        'aleatório. As buscas utilizam amostras de 100 chaves. Na listagem, a '
        'comparação considera todos os registros. Na fila, aproximadamente 1.000 '
        'produtos são elegíveis para reposição.'
    )))
A(Paragraph('<b>Tabela 3.</b> Comparações registradas ou calculadas para n = 10.000.', styles['Legenda']))
A(make_table(T3, [150, 85, 85, 95]))
A(Spacer(1, 8))
A(P((
        'A tabela confirma o comportamento previsto pela análise assintótica. Na busca '
        'inexistente, a lista faz 100 × 10.000 comparações, enquanto a AVL realiza '
        'cerca de 1.300. Na ordenação, o Selection Sort faz 49.995.000 comparações; o '
        'Merge Sort faz 120.264 comparações observadas. Na fila, a ordenação '
        'quadrática de cerca de 1.000 itens foi substituída por operações de heap.'
    )))
A(P((
        'A Tabela 4 repete as operações afetadas pelas estruturas nos cenários '
        'ordenado e inverso, para 10.000 registros. Esses são os cenários em que uma '
        'árvore binária sem balanceamento degeneraria em lista. Na AVL, os ganhos '
        'ficam na mesma ordem de grandeza do cenário aleatório (de cerca de 35 a 236 '
        'vezes, exceto a reconstrução da fila, em torno de 4 vezes), pois as rotações '
        'mantêm a altura em O(log n) qualquer que seja a ordem de inserção. A busca de '
        'registros existentes teve ganho menor nesses cenários (41,46 e 49,95 vezes '
        'contra 96,15 no aleatório); como o tempo da otimizada ficou entre 0,15 e 0,39 '
        'ms, valores muito pequenos, parte da diferença pode vir do ambiente '
        'virtualizado e não foi investigada.'
    )))
A(Paragraph('<b>Tabela 4.</b> Tempos médios nos cenários ordenado e inverso, n = 10.000.', styles['Legenda']))
A(make_table(T4, [78, 48, 50, 58, 68, 48, 58]))
A(Spacer(1, 8))
for n, leg, nota, fig in [
 (1,'Crescimento do tempo de listagem ordenada por estoque.',(
        'A Figura 1 evidencia que o tempo da versão base cresce rapidamente com o '
        'volume, enquanto o Merge Sort mantém crescimento compatível com O(n log n).'
    ),'fig_lista.png'),
 (2,'Crescimento do tempo de busca por registro inexistente.',(
        'A Figura 2 mostra o efeito da busca sequencial na versão base. A AVL reduz a '
        'quantidade de comparações e mantém a altura limitada, independentemente de os '
        'códigos terem sido inseridos em ordem crescente, decrescente ou aleatória.'
    ),'fig_busca.png'),
 (3,'Tempo para reconstrução da fila de prioridade.',(
        'A Figura 3 mostra que a sobrecarga do heap aparece em volumes pequenos, mas '
        'se torna vantajosa quando há muitos itens elegíveis. O ganho em 10.000 '
        'registros no cenário aleatório foi de aproximadamente 4,33 vezes.'
    ),'fig_heap.png')]:
    A(Image(str(ROOT/fig), width=13.5*cm, height=5.9*cm))
    A(Paragraph(f'<b>Figura {n}.</b> {leg}', styles['Legenda']))
    A(Paragraph(nota, styles['Nota']))

A(SH('4.2 Discussão das otimizações'))
A(P((
        '<b>Árvore AVL — o que foi feito:</b> o cadastro principal de produtos passou '
        'de lista para AVL manual, incluindo inserção, busca, remoção, atualização de '
        'altura, fator de balanceamento e rotações simples e duplas. <b>Por que:</b> a '
        'busca linear da lista custa O(n), e árvores binárias não balanceadas podem '
        'degenerar; a AVL garante altura O(log n). <b>Impacto:</b> com 10.000 '
        'registros, 100 buscas inexistentes caíram de 32,836 ms para 0,122 ms, e 100 '
        'remoções distribuídas caíram de 25,263 ms para 0,621 ms. O custo é maior '
        'complexidade de implementação e armazenamento de ponteiros e alturas; em n = '
        '100, a inserção e a remoção ainda foram mais lentas.'
    )))
A(P((
        '<b>Merge Sort — o que foi feito:</b> o relatório real de produtos por estoque '
        'passou a ordenar com Merge Sort manual. <b>Por que:</b> o Selection Sort '
        'realiza O(n²) comparações; o Merge Sort divide e intercala em O(n log n). '
        '<b>Impacto:</b> para 10.000 produtos, o tempo médio caiu de 3.950,612 ms para '
        '27,540 ms, ganho de 143,45 vezes. O custo é memória auxiliar O(n) e '
        'implementação recursiva.'
    )))
A(P((
        '<b>Heap binário — o que foi feito:</b> a fila de prioridade passou a ser um '
        'heap máximo manual, com subida na inserção e descida na remoção. <b>Por '
        'que:</b> a ordenação completa da fila por Selection Sort custava O(k²). '
        '<b>Impacto:</b> com aproximadamente 1.000 itens elegíveis, a reconstrução '
        'caiu de 27,525 ms para 6,351 ms, ganho de 4,33 vezes. Para 100 produtos, o '
        'heap foi mais lento (0,036 ms contra 0,016 ms), devido ao custo constante da '
        'estrutura. A fila é reconstruída nas mesmas situações em que a versão base a '
        'atualizava, e por isso o ganho se limita ao custo da reconstrução.'
    )))
A(SH('4.3 Teoria e prática; custos e limitações'))
A(P((
        'Os resultados acompanham as classes de complexidade esperadas: buscas e '
        'remoções na AVL crescem aproximadamente com a altura da árvore; o Merge Sort '
        'reduz o número de comparações de quadrático para n log n; e o heap evita '
        'reordenar integralmente a fila a cada inserção. Os tempos não coincidem '
        'exatamente com as curvas teóricas porque incluem alocação de objetos, '
        'chamadas de função, recursão, cópias e custo de execução do interpretador.'
    )))
A(P((
        'Nem todas as operações melhoraram em todos os volumes. Para 100 registros, a '
        'inserção incremental e a remoção foram mais rápidas na lista; a reconstrução '
        'da fila também foi mais rápida na versão base. Isso ocorre porque a lista '
        'possui operações simples e baixo custo constante. A AVL armazena altura e '
        'executa comparações e rotações; o heap mantém sua propriedade a cada '
        'operação. Esses custos adicionais só são compensados quando o volume cresce.'
    )))
A(P((
        'A massa de dados para a fila foi construída com cerca de 10% de produtos '
        'elegíveis, para representar uma fila menor que o cadastro completo. O '
        'relatório de ordenação foi medido no cenário aleatório porque o Selection '
        'Sort realiza o mesmo número de comparações para qualquer ordem inicial. As '
        'buscas e remoções utilizaram amostras de 100 operações, portanto os tempos '
        'dessas amostras não devem ser interpretados como tempo para percorrer todos '
        'os registros. Outra limitação é o ambiente virtualizado: embora as duas '
        'versões tenham sido executadas no mesmo ambiente, os tempos absolutos podem '
        'variar em outro computador. A ordem entre produtos com o mesmo estoque ou a '
        'mesma prioridade pode diferir entre as versões, pois o Selection Sort da base '
        'não é estável, enquanto o Merge Sort e o heap da otimizada desempatam de '
        'forma determinística; os testes verificam a preservação dos mesmos registros, '
        'valores e prioridades, e não a ordem relativa de empates.'
    )))

A(H('5. Conclusão'))
A(P((
        'O trabalho atingiu os objetivos de substituir o cadastro principal por uma '
        'AVL manual, disponibilizar as três travessias, aplicar Merge Sort a um '
        'relatório real e implementar uma otimização adicional por heap binário. As '
        'medições mostram ganhos expressivos em busca, ordenação e reconstrução da '
        'fila nos maiores volumes. Também evidenciam que as estruturas mais '
        'sofisticadas não são necessariamente mais rápidas para conjuntos pequenos.'
    )))
A(P((
        'As funcionalidades de produtos, fornecedores, movimentação de estoque, '
        'histórico reversível, fila e relatórios foram mantidas na versão otimizada. '
        'Os testes automatizados validaram rotações, remoções, busca, travessias, '
        'ordenação e prioridade. Como limitações, destacam-se o ambiente virtualizado, '
        'o tamanho das amostras de inserção, remoção e busca, e o custo adicional de '
        'memória e manutenção das estruturas.'
    )))
A(H('6. Trabalhos Futuros'))
A(P((
        'Como continuidade, três estratégias podem ser investigadas. (1) Uma tabela '
        'hash manual para consulta de fornecedores por código atacaria a busca linear '
        'O(n); o ganho esperado no caso médio seria próximo de O(1), validado com '
        'colisões e diferentes fatores de carga. (2) Índices secundários para estoque '
        'mínimo e nome de produto reduziriam a necessidade de percorrer todos os '
        'produtos em filtros específicos; a validação compararia o custo de '
        'atualização dos índices com o tempo das consultas. (3) Uma árvore B ou B+ '
        'persistida em disco seria adequada a cadastros muito maiores que a memória '
        'disponível; o ganho seria avaliado por leituras e escritas de páginas e tempo '
        'de consulta.'
    )))

A(H('Referências'))
for r in [
 (
        'ADELSON-VELSKY, G. M.; LANDIS, E. M. An algorithm for the organization of '
        'information. <i>Doklady Akademii Nauk SSSR</i>, v. 146, p. 263–266, 1962. '
        '(Tradução: Soviet Mathematics Doklady, v. 3, p. 1259–1263.)'
    ),
 (
        'ANDRADE, J. C. <i>AED — Tema 6: Algoritmos de Ordenação — Parte 2</i>. '
        'Material de aula. UNIFAN — Centro Universitário Nobre, 2026a.'
    ),
 (
        'ANDRADE, J. C. <i>AED — Tema 7: Introdução a Árvores</i>. Material de aula. '
        'UNIFAN — Centro Universitário Nobre, 2026b.'
    ),
 (
        'ANDRADE, J. C. <i>AED — Tema 8: Árvores AVL — Revisado</i>. Material de aula. '
        'UNIFAN — Centro Universitário Nobre, 2026c.'
    ),
 'CORMEN, T. H. et al. <i>Introduction to Algorithms</i>. 4. ed. Cambridge: MIT Press, 2022.',
 (
        'GOODRICH, M. T.; TAMASSIA, R.; GOLDWASSER, M. H. <i>Data Structures and '
        'Algorithms in Python</i>. Hoboken: Wiley, 2013.'
    ),
 (
        'PYTHON SOFTWARE FOUNDATION. <i>time — Time access and conversions: '
        'perf_counter</i>. Python 3 Documentation, 2026. Disponível em: '
        'https://docs.python.org/3/library/time.html. Acesso em: 27 nov. 2026.'
    ),
 (
        'WILLIAMS, J. W. J. Algorithm 232: Heapsort. <i>Communications of the ACM</i>, '
        'v. 7, n. 6, p. 347–348, 1964.'
    )]:
    A(Paragraph(r, styles['Referencias']))

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=3 * cm, leftMargin=3 * cm,
    topMargin=3.5 * cm, bottomMargin=2.5 * cm,
    title='TDE 2 - ERP de varejo', author='Grupo UNIFAN',
)
doc.build(story)
print(OUT)
