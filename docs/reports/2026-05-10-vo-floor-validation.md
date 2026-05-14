# VO/RTAB-Map no chao — 2026-05-10 a 2026-05-14

## Escopo

Baterias no chao apos destravar RGB-D simultaneo do Kinect no ROS. O objetivo foi validar RGB-D + IMU + TF + `rgbd_odometry` usando motores apenas como atuadores open-loop. A odometria de rodas/Arduino nao foi usada, pois o Hall/encoder esquerdo esta incompleto.

Artefatos:

- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v69-floor-rgbd-imu-tf-gate/`
- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v70-floor-vo-baseline-stationary/`
- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v71-floor-open-loop-short-forward/`
- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v72-floor-open-loop-arc-rclpy/`
- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v73-floor-sync005-conditional-forward/`
- `artifacts/testlogs/2026-05-10-vo-floor-validation/raspi-v74-floor-slam-tf-recheck/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v86-floor-rgbd-imu-tf-preflight/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v87-floor-odom-stationary-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v88-floor-odom-translation-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v89-floor-slam-rotation-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v90-floor-slam-arc-tf-recheck-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v91-floor-slam-stationary-control-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v92-floor-slam-robust-stationary-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v93-floor-slam-robust-slow-straight-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v94-floor-slam-registered-depth-stationary-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v95-floor-slam-registered-depth-slow-straight-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v96-floor-slam-robust-stationary-fixed-runner-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v97-floor-slam-robust-micro-straight-sync005/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v98-floor-slam-robust-slow-straight-sync005-fixed/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v99-floor-slam-robust-slow-straight-sync003-fixed/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v100-floor-slam-robust-slow-straight-sync003-repeat-best/`

Artefatos adicionais ate o checkpoint 2026-05-14:

- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v120-floor-slam-slow-straight-sync003-repeat-h/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v123-floor-slam-bootstrap-motion-warmup-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v127-floor-slam-mapability-oneway-long-lighton-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v128-floor-slam-mapability-forward-reverse-long-lighton-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v132-floor-slam-mapability-oneway-extended-lighton-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v134-floor-slam-mapability-gentle-l-arc-lighton-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v138-floor-slam-yawdiag-stationary-waitimu-false-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v141-floor-slam-waitimu-ab-short-l-arc-waittrue-q10-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v147-floor-slam-turn-left-more-two-pulses-after-v146-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v156-floor-slam-motoradjusted-stationary-lighton-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v157-floor-slam-motoradjusted-forward-lin024-short-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v158-floor-slam-motoradjusted-forward-lin024-segmented-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v159-floor-slam-motoradjusted-forward-gentle-clockwise-arc-sync0025/`
- `artifacts/testlogs/2026-05-11-vo-rtab-validation/raspi-v160-floor-slam-motoradjusted-clockwise-180-total-sync0025/`

Visualizacoes offline exportadas para o notebook `aiquitude` ficam em
`artifacts/visualizations/2026-05-11-vo-rtab-validation/`, incluindo os recortes
`v121-v125/`, `v126-v130/`, `v131-v135/`, `v136-v140-yawdiag/`,
`v141-v145-waitimu-ab/`, `v146-turn180-left/`, `v147-turn-left-more/`,
`v148-v150-postturn/` e `v156-v160-motoradjusted/`.

## Resultado consolidado

A frente evoluiu de uma primeira validacao de VO/TF curta no chao para um baseline
de micro-mapeamento controlado com RTAB-Map. A cadeia RGB-D + IMU + TF foi
desbloqueada apos a correcao do GND do Kinect/Arduino, e as baterias posteriores
confirmaram DBs uteis em trajetorias curtas.

O baseline operacional atual, apos as baterias v121-v160, e: luz ligada, topicos
raw locais no `raspi`, `approx_sync_max_interval:=0.025`, `wait_imu_to_init:=true`,
wheel odom fora do pipeline e avancos curtos com `linear.x=-0.24`. Os melhores
candidatos recentes para evidenciar micro-mapeamento com motor ajustado sao v157
e v158. Ainda nao tratar como SLAM robusto nem navegacao autonoma; v160 foi
contaminado por contato com sofa/intervencao manual e deve ficar fora da leitura
de qualidade de SLAM.

## v69 — gate RGB-D + IMU + TF

Entradas principais passaram:

| Topico/TF | Evidencia |
|---|---|
| `/image_raw` | aproximadamente 29.2–30.2 Hz |
| `/depth/image_raw` | aproximadamente 28.7–30.0 Hz |
| `/imu/data` | aproximadamente 50 Hz |
| `/camera_info` | `frame_id: kinect_rgb_optical_frame` |
| `base_link -> kinect_rgb_optical_frame` | transform presente |
| `base_link -> kinect_depth_optical_frame` | transform presente |
| `base_link -> imu_link` | transform presente |

Os primeiros avisos de `tf2_echo` sobre frame inexistente ocorreram antes de a arvore TF chegar ao processo de echo; em seguida as transforms foram impressas e consideradas presentes.

## v70 — VO baseline parado

Com a configuracao padrao do launch (`approx_sync_max_interval=0.01`), o `rgbd_odometry` chegou a publicar odometria valida, com qualidades como `70`, `68`, `80` e `89`. Depois voltou a alternar para `quality=0`, `Registration failed: Not enough inliers` e avisos de dados/sincronizacao.

Leitura: RGB-D/IMU/TF eram suficientes para iniciar VO, mas a configuracao padrao estava apertada para os atrasos/jitter reais do pipeline.

## v71 — pulso curto via CLI

Rodada inconclusiva. O arquivo de pulso ficou vazio e nao ha evidencia confiavel de que o comando de movimento tenha sido publicado como planejado. Nao usar v71 como validacao de motor nem de VO.

## v72 — arco open-loop com monitor rclpy

O comando rclpy foi iniciado, mas o monitor Python falhou ao ler a covariancia (`ValueError` por tratar array como booleano). O log do RTAB-Map ficou majoritariamente em `Registration failed` e `Odom: quality=0`. Esta rodada nao valida VO estavel.

## v73 — VO valida com sync relaxado

Mudanca aplicada:

```text
approx_sync_max_interval:=0.05
```

O monitor rclpy registrou odometria valida antes e depois do pulso open-loop:

```text
before_count=14 before_valid=14
odom_count=42 valid_count=42
```

A posicao estimada mudou durante a janela:

```text
inicio: x=0.0090, y=0.0021
fim:    x=0.0168, y=0.0170
```

A covariancia permaneceu baixa, nao `9999`, por exemplo:

```text
cov0 final ~= 1.4e-05
```

O recheck posterior confirmou TF dinamico `odom -> base_link`:

```text
Translation: [0.018, 0.024, -0.002]
Rotation valida
```

Leitura: esta e a primeira evidencia forte de VO RGB-D no chao com IMU e motores apenas como atuador open-loop. A correcao de sync foi determinante.

## v74 — checagem SLAM/TF global

`map -> odom` apareceu e ficou estavel perto de identidade:

```text
Translation: [0.000, 0.000, -0.000]
Rotation proxima de identidade
```

`map -> base_link` direto nao foi capturado de forma robusta na janela do `tf2_echo`. Como `odom -> base_link` foi confirmado separadamente em v73 e `map -> odom` em v74, a arvore completa provavelmente esta proxima de funcionar, mas ainda precisa de uma bateria dedicada com monitor continuo de TF.

## Checkpoint v86-v90 — motores no chao, VO e RTAB-Map — 2026-05-11

Depois da bateria de motores/encoders no chao, a locomocao open-loop foi usada
para repetir a validacao RGB-D/IMU/TF/VO e tentar consolidar SLAM. O sinal visual
de translacao estava invertido no conjunto atual; portanto, nestas rodadas,
`linear.x < 0` foi tratado como frente visual e `linear.x > 0` como re visual.
`ENC` continuou apenas como evidencia auxiliar de movimento, nao como odometria.

Resumo das rodadas:

| Run | Objetivo | Evidencia principal | Leitura |
|---|---|---|---|
| v86 | preflight RGB-D/IMU/TF sem movimento | `/image_raw` ~30 Hz, `/depth/image_raw` ~28 Hz, `/imu/data` ~50 Hz; `base_link -> kinect_rgb_optical_frame` presente | sensores e TF estatico seguem bons |
| v87 | `rgbd_odometry` estacionario com `approx_sync_max_interval:=0.05` | `odom_rows=439`, `odom_count_last=77`, drift ~`0.003 m`, sem ticks | VO parado esta valido/estavel em janela curta |
| v88 | VO com translacao frente/re open-loop | ticks `L=66`, `R=66`; `odom_count_last=58`; muitos `Registration failed`, `quality=0` durante movimento | movimento real ocorreu, mas VO perdeu robustez com deslocamento |
| v89 | RTAB-Map com rotacao no lugar | ticks `L=21`, `R=19`; topicos namespaced `/rtabmap/mapData` e `/rtabmap/map` existiram; DB `rtabmap.db` ficou com 25 `Node`, 25 `Data`, 27 `Link` e 6674 `Feature`; RTAB-Map tambem reportou falta de odometria | houve extracao bruta/ruim para DB, mas sem TF global utilizavel e sem SLAM consolidado |
| v90 | RTAB-Map com arco frente/re e rechecagem TF | ticks `L=47`, `R=16`; topicos namespaced existiram, mas DB ficou vazio (`Node=0`, `Data=0`); `map` ausente nos echoes; RTAB-Map reportou falta de odometria | arco nao sustentou odometria suficiente para mapa |

Interpretação: a cadeia de sensores e TF nao regrediu. A diferenca clara e entre
o robo parado e o robo em movimento: parado, `rgbd_odometry` publica poses com
drift pequeno; com translacao, rotacao ou arco, a qualidade visual cai e aparecem
muitos `Registration failed: Not enough inliers`/`quality=0`. Em `slam_rtabmap`,
isso deixa o RTAB-Map sem odometria confiavel, com mensagens como `RGB-D SLAM
mode is enabled, memory is incremental but no odometry is provided`. A v89 ainda
gerou um banco bruto com nos/dados/features, mas sem TF global robusto
`map -> odom`/`map -> base_link`; a v90 ficou vazia. Observacao: os topicos de
mapa sao namespaced (`/rtabmap/mapData`, `/rtabmap/map`), portanto checks em
`/mapData` sem namespace nao sao validos para concluir ausencia de publicacao.

Conclusao operacional deste checkpoint: motores agora servem para gerar movimento
real no chao, mas o bloqueio imediato para SLAM nao e mais atuacao; e robustez da
VO durante movimento. As proximas baterias devem reduzir agressividade do
movimento e/ou ajustar VO: movimentos mais lentos e com mais textura no campo de
visao, menor rotacao pura, reavaliar `approx_sync_max_interval` abaixo de `0.05`
por causa dos avisos de diff RGB-depth acima de 20 ms, e considerar parametros de
`rgbd_odometry` que tolerem menos desfoque/perda de inliers. Ate nova validacao,
RTAB-Map ainda nao deve ser tratado como mapeamento consolidado no chao, embora
a v89 ja sirva como primeira extracao bruta para inspecao offline.

### Reanalise v87-v90 antes da bateria v91-v100

A recontagem dos logs confirmou que a falha imediata ocorre antes do grafo do
RTAB-Map: o `rgbd_odometry` perde inliers e passa a publicar odometria nula ou
sem qualidade suficiente. A v87 estacionaria teve 212 mensagens de qualidade de
odom, apenas uma com `quality=0` e nenhum `Registration failed`. A v88, com
translacao, ainda teve mediana de qualidade proxima de 59, mas ja acumulou 46
`Registration failed` e 20 mensagens `quality=0`. A v89, com rotacao, manteve
odom parcial suficiente para gravar um DB bruto, mas teve 129 falhas de registro
e 64 amostras `quality=0`. A v90 colapsou completamente: 252/252 mensagens com
`quality=0`, 503 `Registration failed` e DB vazio.

Os avisos de diferenca temporal entre RGB e depth aparecem em todas as rodadas,
com mediana ao redor de 22-23 ms e maximos proximos de 48 ms. Como a v87 e parte
da v89 funcionaram apesar desses avisos, o sync sozinho nao explica toda a falha;
ele deve ser tratado como fator de fragilidade quando combinado com movimento,
baixa textura, blur e possivel desalinhamento geometrico RGB-depth. O caminho
oficial em teste continuava usando `/image_raw`, `/depth/image_raw` e
`/camera_info` RGB. Isso so e geometricamente ideal se o depth estiver registrado
no frame RGB; por isso a proxima bateria deve testar tambem `depth_image_proc`
`register_node`, alimentando o VO/RTAB com depth registrado no RGB, alem de
testar parametros conservadores de odometria visual.

Plano da bateria seguinte: manter `ENC` fora do pipeline, reduzir movimentos,
desligar UIs (`rtabmap_viz`/RViz), registrar DB por rodada e comparar uma matriz
curta com controle estacionario, parametros robustos (`Reg/Force3DoF`,
`Odom/Holonomic=false`, reset curto e `Vis/MinInliers` menor) e variante com
depth registrado. A segunda bateria deve ser replanejada depois da analise da
primeira, sem mudar varias variaveis de uma vez.

## Baterias v91-v100 — RTAB-Map robusto e extracoes brutas — 2026-05-11

A bateria v91-v95 confirmou que extracoes brutas de RTAB-Map sao repetiveis,
mas tambem revelou uma falha do runner de movimento: o script ainda testava
`msg.pose.covariance` como booleano, o que abortou a coleta durante o primeiro
segmento em todos os runs. Por isso v91-v95 devem ser lidos como extracoes
majoritariamente estacionarias/quase estacionarias, nao como validacao completa
dos segmentos `slow-straight`. Mesmo assim, todos geraram DB nao vazio, o que ja
superou o colapso da v90.

| Run | Configuracao | Movimento real | Evidencia principal | Leitura |
|---|---|---|---|---|
| v91 | baseline SLAM raw, `approx_sync_max_interval=0.05` | nenhum (`ticks=0/0`) | DB `Node=14`, `Feature=11666`; qualidade mediana `61.5` | controle voltou a gerar extracao bruta, diferente da v90 vazia |
| v92 | raw + `Reg/Force3DoF`, `Odom/Holonomic=false`, `ResetCountdown=1`, `Vis/MinInliers=10` | nenhum (`ticks=0/0`) | DB `Node=15`, `Feature=12527`; qualidade mediana `63`; menos falhas que v91 | parametros robustos ajudaram levemente parado |
| v93 | robusto raw + `slow-straight`, mas runner abortou cedo | nenhum util (`ticks=0/0`) | DB `Node=17`, `Feature=14221`; qualidade mediana `56.5` | nao valida movimento; ainda assim DB cresceu parado/quase parado |
| v94 | robusto + depth registrado via `depth_image_proc` parado | nenhum (`ticks=0/0`) | DB `Node=11`, `Feature=11000`; delay mediano `~1.06 s` | depth registrado funcionou, mas aumentou delay e nao melhorou a extracao |
| v95 | robusto + depth registrado + `slow-straight`, mas runner abortou cedo | nenhum util (`ticks=0/0`) | DB `Node=5`, `Feature=5000`; delay mediano `~1.04 s` | pior combinacao da bateria; nao seguir com depth registrado por enquanto |

Depois de corrigir o runner de covariancia, a bateria v96-v100 foi replanejada
para manter o caminho raw, abandonar temporariamente o depth registrado e testar
movimento real com os parametros robustos. O melhor resultado foi v99: mesma
trajetoria `slow-straight` da v98, mas com janela de sync menor (`0.03` em vez de
`0.05`). A v100 repetiu v99 para checar reprodutibilidade; gerou DB ainda maior,
mas com muito mais `quality=0`, portanto confirmou gravacao de DB sob movimento,
nao confirmou a mesma robustez de VO da v99.

| Run | Configuracao | Movimento real | Evidencia principal | Leitura |
|---|---|---|---|---|
| v96 | robusto raw parado, runner corrigido, sync `0.05` | nenhum (`ticks=0/0`) | DB `Node=27`, `Feature=22572`; `/rtabmap/odom` ~1.9 Hz; `map -> odom` e `map -> base_link` presentes | controle parado forte; ha drift visual mesmo sem ticks (`~3 cm` no CSV) |
| v97 | robusto raw, micro-pulsos frente/re, sync `0.05` | sim, ticks `L 0->4`, `R 0->2` | DB `Node=23`, `Feature=19249`; qualidade mediana `58`; `map -> base_link` presente | primeira extracao da bateria com movimento real confirmado, mas odom estimou yaw grande |
| v98 | robusto raw, `slow-straight`, sync `0.05` | sim, ticks `L 4->7`, `R 2->8` | DB `Node=24`, `Feature=20078`; qualidade mediana `55.5`; 57 falhas de registro | movimento real com DB, mas ainda fragil e com mapData pouco observado no hz |
| v99 | robusto raw, `slow-straight`, sync `0.03` | sim, ticks `L 7->15`, `R 8->16` | DB `Node=41`, `Feature=34390`; `Registration failed=1`; `/rtabmap/odom` ~2.1 Hz; `map -> base_link` presente | melhor resultado ate agora: sync mais fechado reduziu falhas e manteve extracao durante movimento |
| v100 | repeticao adaptativa da v99 | sim, ticks `L 15->23`, `R 16->24` | DB `Node=44`, `Feature=36362`; `/rtabmap/odom` ~2.4 Hz; mas `quality=0` em 102/156 e 113 falhas de registro | repetiu a gravacao de DB sob movimento, mas nao repetiu a robustez visual da v99 |

Conclusao daquele checkpoint v91-v100: ja havia extracoes brutas repetidas do RTAB-Map, inclusive
com movimento real confirmado por ticks. A configuracao mais promissora naquele momento era
`/image_raw` + `/depth/image_raw` + `/camera_info`, parametros robustos e
`approx_sync_max_interval=0.03`. O depth registrado nao deveria ser promovido a
baseline naquele momento porque aumentou o delay e reduziu os nos gravados. A v99 foi
tratada como baseline tecnico para a rodada seguinte: ela combinou movimento
real, DB mais denso e quase nenhuma falha de registro. A v100 mostra que o
resultado ainda nao e plenamente reprodutivel; portanto, o proximo passo deve
ser repetir essa linha com cena mais controlada/texturizada e talvez reduzir ainda
mais as fontes de jitter antes de buscar mapa bonito. Esta leitura historica foi
superada pelas baterias v121-v160, que convergiram para luz ligada,
`approx_sync_max_interval=0.025` e motores ajustados.

## Baterias v101-v120 — robustez, retries e novo candidato pre-iluminacao — 2026-05-11

As rodadas v101-v120 continuaram a mesma frente, mas adicionaram retries de
bringup, rechecagem de DB direto e tentativas de substituir runs invalidados por
falhas de runner/Kinect/topicos. Uma licao importante foi que, em alguns runs
antigos, o `99-summary.txt` subestimou a contagem real no `rtabmap.db`; por isso,
quando houver divergencia, a consulta direta ao DB deve ser preferida para contar
`Node`/`Feature`.

Resumo operacional:

| Run(s) | Evidencia principal | Leitura |
|---|---|---|
| v101-v104 | DBs diretos maiores que alguns summaries; por exemplo v102 teve DB real `Node=93`, `Feature=72122` | confirma que a extracao existia, mas summaries antigos nao sao sempre a fonte mais fiel |
| v112 | ticks e movimento, mas DB vazio e `did_not_receive_5s=22` | invalida como mapa; evidencia de fragilidade de startup/sync |
| v116-v119 | falhas de runner/timeout/topicos/bringup/Kinect | nao usar como evidencia experimental, apenas como diagnostico de harness |
| v120 | `Node=48`, `Feature=30951`, `quality_zero=1/181`, `registration_failed=0`, `did_not_receive_5s=0`, `odom_reset=0`, ticks `12/8` | melhor candidato recente antes das baterias com luz; util para inspeção offline, mas ainda nao mapa robusto |

A v120 manteve o caminho raw local no `raspi` e confirmou que a frente ja podia
gerar DB util sob movimento curto. Ainda assim, a trajetoria era curta e a metrica
antiga de yaw misturava o heading inicial da IMU com drift real; portanto, v120
nao deve ser apresentada como SLAM consolidado.

## Baterias v121-v130 — sync `0.025`, warmup separado e luz ligada — 2026-05-11

A bateria v121-v125 separou um `warmup_zero` nao pontuado da janela de analise e
comparou `approx_sync_max_interval` em `0.03`, `0.025` e `0.020`. A melhor
combinacao da bateria foi `0.025`: v123 teve `Node=64`, `Feature=54101`,
`quality_zero=1/220`, `registration_failed=0`, e v125 repetiu a escolha com
`Node=55`, `Feature=37386`, `quality_zero=1/207`, `registration_failed=0`.

| Run | Condicao | Evidencia principal | Leitura |
|---|---|---|---|
| v121 | estacionario, sync `0.03` | `quality_zero=101/242`, `registration_failed=100` | controle parado ruim; cena/iluminacao/visao ainda limitavam |
| v122 | movimento, sync `0.03` | `quality_zero=5/235`, `registration_failed=4` | melhor que v121, mas nao limpo |
| v123 | movimento, sync `0.025` | `quality_zero=1/220`, `registration_failed=0` | melhor equilibrio da bateria |
| v124 | movimento, sync `0.020` | `quality_zero=9/194`, `registration_failed=8` | sync mais apertado piorou |
| v125 | repeticao do sync `0.025` | `quality_zero=1/207`, `registration_failed=0` | confirma `0.025` como baseline operacional |

Com a luz do quarto ligada, a bateria v126-v130 melhorou claramente a qualidade
visual dos keyframes/storyboards. Todos os runs ficaram sem `did_not_receive_5s`,
sem `odom_reset`, com `registration_failed=0` e `quality_zero=1`.

| Run | Condicao | Evidencia principal | Leitura |
|---|---|---|---|
| v126 | estacionario, luz ligada | `Node=75`, `Feature=65672`, ticks `0/0` | controle forte da cena iluminada |
| v127 | reta longa so ida | `Node=62`, `Feature=50046`, ticks `6/6` | melhor candidato visual limpo da bateria |
| v128 | ida/volta longa | `Node=54`, `Feature=48896`, ticks `13/13` | bom para consistencia/retorno |
| v129 | arco suave positivo | `Node=48`, `Feature=42369`, ticks `3/4` | valido, mas menos rico |
| v130 | arco suave negativo | `Node=58`, `Feature=46344`, ticks `3/4` | valido, com yaw maior que v127/v128 |

Leitura consolidada: luz ligada e `approx_sync_max_interval=0.025` viraram o
baseline pratico para novas rodadas. O RTAB-Map continuava sensivel a trajetoria e
iluminacao, mas ja havia evidencia de VO/DB util em micro-movimentos.

## Baterias v131-v150 — micro-mapeamento incremental, yaw e giros — 2026-05-11

A bateria v131-v135 aumentou a ambicao sem pular para mapa grande. v131 foi um
controle estacionario longo bom (`Node=95`, `Feature=86068`, `quality_zero=1/361`,
`registration_failed=0`), v132 foi uma reta estendida util (`Node=50`,
`Feature=44015`, ticks `5/6`) e v134 um L/arco suave util (`Node=54`,
`Feature=48727`, ticks `4/4`). v133 nao colapsou, mas teve `did_not_receive_5s=1`
e ticks assimetricos `9/18`, entao o run de stretch v135 foi corretamente pulado
pelo gate do runner.

O diagnostico v136-v145 corrigiu a interpretacao do yaw. O “yaw gigante no
warmup” vinha majoritariamente de duas coisas: samples pre-odom começavam em yaw
zero no CSV, e a primeira odometria do RTAB-Map era inicializada pela IMU quando
`wait_imu_to_init=true`. Como o filtro de IMU nao usa magnetometro (`use_mag:
false`), esse heading inicial e arbitrario. Ao medir apenas depois da primeira
amostra de `/rtabmap/odom`, o drift parado ficou baixo: por exemplo v136 teve
`first_yaw=-79.35 deg`, mas `warmup_after_first=-0.026 deg` e
`post_zero=-0.133 deg`; v138 com `wait_imu_to_init=false` removeu o heading inicial
(`first_yaw=-0.118 deg`), mas essa configuracao degradou fortemente os runs de
movimento em v142-v145. Portanto, a decisao operacional foi manter
`wait_imu_to_init=true`, corrigir a metrica de yaw e nao tratar o heading inicial
como drift fisico.

Os giros v146-v147 foram uteis para calibracao fisica, mas nao para mapa bonito.
O sinal de giro fisico observado ficou: `angular_z < 0` gira anti-horario/esquerda
e `angular_z > 0` gira horario/direita. v146, com `angular_z=-1.3` em dois pulsos
de 1.2 s, girou fisicamente apenas cerca de 30-45 graus e teve VO fraca
(`quality_zero=305/442`, `registration_failed=12`). v147, com `angular_z=-2.0` em
dois pulsos de 2.0 s, completou visualmente o restante de uma rotacao aproximada
de 180 graus e foi melhor (`quality_zero=3/208`, `registration_failed=2`), mas
ainda nao deve ser usado como medidor absoluto de angulo. Giro puro segue sendo
um caso de stress para VO/RTAB-Map.

Depois do giro, v148 foi bom como controle parado (`Node=59`, `Feature=31377`,
`quality_zero=1/238`, `registration_failed=0`). Ja v149 e v150 geraram DBs, mas o
operador observou movimento fisico quase nulo; os ticks tambem foram baixos
(`1/4` e `1/2`). Esses runs explicaram a necessidade da bateria motor-only de
deadband registrada em `docs/reports/2026-05-10-motor-validation.md`.

## Bateria v156-v160 — VO com motores ajustados — 2026-05-14

Depois da bateria motor-only v151-v155, os avancos de VO foram refeitos com
`linear_x=-0.24`, luz ligada, `approx_sync_max_interval=0.025`,
`wait_imu_to_init=true`, filas 10 e wheel odom fora do pipeline. A v160 tentou um
giro horario total de 180 graus no fim da bateria, mas foi contaminada por contato
com sofa e ajuste manual rapido do operador; ela nao deve ser usada para avaliar a
qualidade de SLAM.

| Run | Condicao | Evidencia principal | Leitura |
|---|---|---|---|
| v156 | estacionario, luz ligada | `Node=71`, `Feature=59531`, `quality_zero=1/254`, `registration_failed=0`, ticks `0/0` | controle de cena bom |
| v157 | avanco curto `linear_x=-0.24` por 2 s | ticks `20/13`, `Node=54`, `Feature=47375`, `quality_zero=1/201`, `registration_failed=0` | melhor evidencia de avanco real + VO limpa apos deadband |
| v158 | avanco segmentado `-0.24` por 1.5 s + pausa + 1.5 s | ticks `22/19`, `Node=59`, `Feature=45967`, `quality_zero=1/207`, `registration_failed=0` | melhor candidato para micro-mapeamento com motor corrigido |
| v159 | avanco + arco horario suave | ticks `27/30`, `Node=68`, `Feature=38499`, `quality_zero=3/236`, `registration_failed=3` | valido, mas menos limpo que v157/v158 |
| v160 | giro horario total pretendido | ticks `26/2`, `Node=27`, `Feature=15727`, `quality_zero=43/193`, `registration_failed=63`, `did_not_receive_5s=9` | **invalidado** por contato com sofa/intervencao manual; nao comparar como falha algoritmica pura |

Leitura consolidada da v156-v160: a atuacao open-loop deixou de ser o gargalo
imediato para micro-mapeamento curto quando se usa `linear_x=-0.24`. Os melhores
runs para figuras e narrativa tecnica desta fase sao v157 e v158; v159 serve como
variante de arco suave; v160 deve aparecer apenas como nota de contaminacao e
risco fisico de giros grandes em ambiente apertado.

## Conclusao e proximos passos

A frente VO/RTAB-Map esta desbloqueada para **micro-mapeamento controlado**, mas
ainda nao deve ser chamada de SLAM robusto ou navegacao autonoma. O baseline
operacional atual, apos v156-v160, e:

1. luz ligada e cena com textura suficiente;
2. topicos raw locais no `raspi`: `/image_raw`, `/depth/image_raw`, `/camera_info`
   e `/imu/data`;
3. `approx_sync_max_interval:=0.025`;
4. `wait_imu_to_init:=true`, tratando o heading inicial da IMU como arbitrario e
   analisando drift apenas depois da primeira odometria real;
5. parametros robustos ja usados nas baterias recentes, mantendo wheel odom/`ENC`
   fora do pipeline;
6. avancos curtos com `linear_x=-0.24`, pausas explicitas e zero final;
7. evitar giro puro longo como evidencia principal de mapa; se for necessario
   reposicionar o robo, registrar como setup ou como run de stress, nao como run
   de qualidade de SLAM.

Proximos passos tecnicos: abrir os DBs v157/v158 no `rtabmap-databaseViewer` no
`aiquitude`, exportar screenshots/trajectory/point cloud preliminar para a
narrativa do TCC, e so depois planejar uma nova bateria incremental com caminho
mais livre. A investigacao de wheel odom deve continuar separada da frente VO ate
a manutencao mecanica dos Hall/imas e nova bateria dedicada.
