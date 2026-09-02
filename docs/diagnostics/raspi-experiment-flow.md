# Fluxo de experimentos no `raspi`

Este documento define o padrao operacional para testes reais do Talus-Droid no
`raspi`. O objetivo e manter evidencias rastreaveis para a validacao tecnica e
para o TCC sem transformar cada teste em um processo pesado demais.

O fluxo atual foi definido durante a frente de validacao do Kinect RGB-D.
Historicamente, falhas do Kinect eram tratadas como bloqueio antes de VO,
RTAB-Map ou SLAM. Em 2026-05-10, apos corrigir o GND incorreto entre Arduino e
Raspberry Pi, a frente `kinect-validation` foi encerrada como bloqueio principal.
As novas frentes devem separar claramente `motor-validation`,
`vo-floor-validation` e futuras baterias de RTAB-Map/SLAM.

## Papel de cada host

| Host | Caminho | Papel |
|---|---|---|
| `raspi` | `/home/felip/talus-droid` | Execucao real do robo, coleta de logs e artefatos, ROS nodes |
| `talus` | `/home/felip/repos/talus-droid` | Repositorio canonico, planejamento, documentacao, commits e analise textual |
| `talus` | `/home/felip/repos/_worktrees/talus-droid/<slug>` | Worktrees opcionais para codigo/docs/config isolados |
| `aiquitude`/notebook com GUI | checkout local quando existir | `rqt`, RViz2, Foxglove/PlotJuggler quando necessario |

O `talus` e headless; nao tratar RViz/rqt nele como fluxo normal de validacao.
Visualizacao remota e apoio de diagnostico, nao substitui os artefatos gerados no
`raspi`. Artefatos devem nascer no `raspi` e depois ser sincronizados para o repo
canonico no `talus` sob `artifacts/testlogs/...`.

## Workspace operacional

- Workspace oficial no `raspi`: `/home/felip/talus-droid`.
- Repo canonico no `talus`: `/home/felip/repos/talus-droid`.
- Evitar worktrees permanentes no `raspi`; o runtime de hardware deve continuar em
  `/home/felip/talus-droid`. Worktrees ficam no `talus` em
  `/home/felip/repos/_worktrees/talus-droid/<slug>` para desenvolvimento, docs e
  revisoes paralelas.

## Run bundle

Cada teste relevante no `raspi` deve gerar um **run bundle**:

```text
artifacts/testlogs/<YYYY-MM-DD-frente>/<host>-vNN-<descricao>/
  experiment.yaml
  notes.md
  <grupos do runner>/round-XXX/
```

Exemplos:

```text
artifacts/testlogs/2026-05-01-kinect-validation/raspi-v10-baseline-medium/
  experiment.yaml
  notes.md
  preflight/round-001/
  isolated-default/round-001/
```

```text
artifacts/testlogs/2026-05-02-kinect-validation/raspi-v11-powered-hub/
  experiment.yaml
  notes.md
  preflight/round-001/
  isolated-default/round-001/
```

### Convencao de nomes

```text
YYYY-MM-DD-<frente>/<host>-vNN-<descricao>
```

Frentes usadas recentemente:

```text
YYYY-MM-DD-kinect-validation/raspi-vNN-<hipotese-ou-condicao>
YYYY-MM-DD-motor-validation/raspi-vNN-<condicao>
YYYY-MM-DD-vo-floor-validation/raspi-vNN-<condicao>
```

Exemplos:

- `2026-05-01-kinect-validation/raspi-v10-baseline-medium`
- `2026-05-10-motor-validation/raspi-v67-suspended-stronger-forward-debug`
- `2026-05-10-vo-floor-validation/raspi-v73-floor-sync005-conditional-forward`


## Checkpoint operacional 2026-05-10

- `kinect-validation` foi encerrada como bloqueio principal apos corrigir o GND
  incorreto entre Arduino/Raspberry Pi.
- Hipoteses USB/libfreenect/VL805/xHCI permanecem como historico diagnostico, mas
  foram rebaixadas sem nova evidencia.
- `motor-validation`: motores podem ser usados como atuadores open-loop via
  `/cmd_vel`; Hall/encoder esquerdo esta incompleto e `ENC` nao deve alimentar VO.
- `vo-floor-validation`: v73 validou VO curta no chao com
  `approx_sync_max_interval:=0.05`, `/rtabmap/odom` valido e `odom -> base_link`
  confirmado.
- Proximas baterias devem focar robustez/continuidade de VO/RTAB-Map, com monitor
  continuo de `/rtabmap/odom`, `odom -> base_link`, `map -> odom` e
  `map -> base_link`.

## Checkpoint operacional 2026-05-14

- A frente VO/RTAB-Map ja produz DBs uteis em micro-movimentos curtos, mas ainda
  deve ser descrita como mapeamento preliminar/VO curta, nao como SLAM robusto ou
  navegacao autonoma.
- Baseline atual para novas baterias curtas: luz ligada, topicos raw locais
  (`/image_raw`, `/depth/image_raw`, `/camera_info`, `/imu/data`),
  `approx_sync_max_interval:=0.025`, `wait_imu_to_init:=true`, wheel odom fora e
  movimentos com pausas/zero final.
- O heading inicial do RTAB-Map com `wait_imu_to_init=true` vem da IMU sem
  magnetometro e pode ser arbitrario; para analisar drift, medir a partir da
  primeira amostra real de `/rtabmap/odom`.
- A calibracao de deadband no chao indicou `linear.x=-0.24` como comando curto
  recomendado para avanco visual; `linear.x=-0.28` deve ser reservado para caminho
  livre. No conjunto atual, frente visual usa `linear.x < 0`.
- Giros puros longos devem ser tratados como setup/stress, nao como evidencia
  principal de mapa. Se houver colisao, contato com obstaculo ou intervencao
  manual, escrever uma observacao no bundle e excluir o run da leitura de
  qualidade de SLAM; foi o caso de `raspi-v160`.

## Checkpoint operacional 2026-05-21

- A bateria `2026-05-21-odom-visual-openloop-validation` confirmou que a VO
  RGB-D/RTAB-Map nao deriva de forma relevante com o robo parado depois da
  inicializacao: `raspi-v166` teve `map_base_yaw_delta=-0.031°`, translacao
  praticamente nula e `registration_failed=0`.
- Avancos curtos com `linear.x=-0.24` continuam sendo o baseline de movimento
  mais util, mas a VO em movimento e intermitente: `raspi-v167` e `raspi-v168`
  registraram DBs uteis, enquanto `raspi-v171` atualizou tarde e teve qualidade
  visual baixa.
- Para motor-only, `linear.x=-0.24` por 2.5 s deu ticks quase simetricos no
  segmento principal (`raspi-v172`: `L=13`, `R=14`). Isso reforca que o robo pode
  executar microdeslocamentos calibraveis, mas ainda sem wheel odom oficial.
- Giro parado exige comando bem maior que os primeiros palpites: `angular.z=0.30`
  e `1.80` nao moveram (`raspi-v170`/`v173`); `angular.z=2.40` iniciou movimento;
  `angular.z=3.00` por 0.7 s foi o melhor baseline curto (`raspi-v175`, ticks
  `L=3`, `R=4` no segmento).
- Uma primeira abertura do Kinect pode falhar apos longo idle (`raspi-v161`:
  `Failed to open Kinect device`). Para baterias futuras, fazer prewarm/retry do
  Kinect antes de contar o primeiro run como evidencia.


## Publicacao de `/cmd_vel` em testes curtos

Para testes reais de motor, especialmente pulsos curtos no chao, nao usar
`timeout <poucos segundos> ros2 topic pub ...` como unica forma de comando. O
CLI do ROS 2 pode gastar parte relevante da janela inicializando o processo e
fazendo discovery DDS; em janelas curtas, isso pode encerrar o publisher antes
de qualquer mensagem util chegar ao `talus_base_bridge`. O sintoma observado e
um bundle com marcadores de fase, mas log de `/cmd_vel` vazio, ticks sem mudanca
e nenhum movimento fisico.

Para pulsos de motor com duracao curta ou quando a direcao do robo precisa ser
observada visualmente, usar um runner persistente em `rclpy` que:

- cria uma unica vez o publisher de `/cmd_vel`;
- espera o grafo estabilizar antes do primeiro pulso;
- publica zero por alguns ciclos antes e depois de cada fase;
- registra em CSV ou log os segmentos executados, `/cmd_vel` pretendido e ticks
  observados;
- envia zero explicito no `finally`/cleanup.

Ao consumir `/rtabmap/odom` no runner, tratar `pose.covariance` como sequencia e
acessar indices diretamente. Nao usar a covariancia como booleano em Python
(`if msg.pose.covariance`), pois em ROS 2 Jazzy isso pode abortar o runner com
`ValueError: The truth value of an array with more than one element is ambiguous`
e transformar um teste de movimento em uma rodada estacionaria/incompleta.

Se for necessario usar `ros2 topic pub` manualmente, manter o publisher vivo por
tempo suficiente para discovery e confirmar no proprio bundle que `/cmd_vel` teve
mensagens nao vazias. Um teste com log de `/cmd_vel` vazio deve ser classificado
como inconclusivo, nao como falha mecanica, falha de firmware ou ausencia real de
movimento.

### Baterias de encoder no chao

Para caracterizar confiabilidade dos encoders/Hall no chao sem transformar os
ticks em odometria oficial, usar baterias com runner persistente `rclpy` e
segmentos bem marcados. O runner deve registrar `04-timeseries.csv` com tempo
relativo, segmento, comando pretendido, `/wheel/left_ticks` e
`/wheel/right_ticks`, alem de um `90-analysis.txt` com deltas por segmento.

Estado observado em 2026-05-11: o sinal visual de translacao esta invertido no
conjunto atual; `linear.x > 0` fez o robo dar re, e `linear.x < 0` deve ser
tratado operacionalmente como frente visual ate correcao posterior de firmware,
bridge ou montagem. Portanto, em baterias de encoder antes dessa correcao:

- frente visual: usar `linear.x` negativo;
- re visual: usar `linear.x` positivo;
- alternar frente/re com duracoes parecidas para manter o robo perto do ponto de
  partida;
- aumentar duracao/velocidade quando o objetivo for acumular ticks, mas manter
  zero explicito entre fases e ao final;
- classificar `ENC` apenas como evidencia de saude relativa dos sensores, nao
  como fonte de odometria para VO/RTAB-Map.



## Execucao por orquestrador com baixo uso de contexto

Baterias reais de testes podem facilmente estourar o contexto do agente se o
orquestrador trouxer logs brutos, summaries inteiros ou bancos RTAB-Map para o
chat. O padrao recomendado e tratar o chat como **controle e decisao**, nao como
transporte de log. Artefatos completos ficam em disco; o agente so deve inserir
no contexto tabelas resumidas, erros principais e decisoes.

Fluxo recomendado para o `orchestrator`:

1. Antes da bateria, carregar contexto por resumo: `tcc-context` ou leitura dos
   relatorios recentes, evitando `read` de muitos `99-summary.txt` completos.
2. Criar/atualizar `todowrite` com fases pequenas: preparar script, rodar
   bateria, sincronizar artefatos, consolidar tabela, documentar conclusoes,
   verificar sync/cleanup. O todo e a ancora de retomada apos compaction.
3. Gerar no `raspi` um runner unico para a bateria, com nomes `vNN`, parametros
   e criterios embutidos. O runner deve escrever logs completos no bundle e
   imprimir no stdout somente marcadores curtos: `START vNN`, `DONE vNN`,
   `FAIL vNN <motivo-curto>` e caminho final do bundle.
4. Rodar baterias longas via `pty_spawn` com `notifyOnExit=true`, nunca por
   `bash` normal com stdout longo. Durante a execucao, nao fazer polling
   frequente: aguardar `<pty_exited>` ou ler `pty_read` apenas quando houver
   falha ou necessidade explicita de progresso.
5. Enquanto a bateria roda, delegar tarefas que nao dependem do output bruto:
   `doc-writer` para revisar estrutura do relatorio, `tcc-context` para comparar
   protocolo/criterios, `explore` para localizar entrypoints. Subagentes devem
   retornar decisoes e paths, nao logs completos.
6. Depois do `<pty_exited>`, usar `pty_read` com limite pequeno para confirmar
   `BATCH_DONE` e caminho dos artefatos. Se o stdout tiver muitas linhas, ler
   apenas o final ou procurar padroes de erro.
7. Sincronizar `raspi -> talus` com `rsync -a` e verificar com
   `rsync -ani --delete`. A verificacao deve ser vazia antes de documentar
   conclusoes.
8. Consolidar resultados com script local que leia os bundles e imprima uma
   tabela curta: `run`, `status`, `db_size`, `nodes`, `odom_ok`, `tf_ok`,
   `erro_principal`, `decisao`. Se precisar de detalhe, abrir um arquivo/trecho
   especifico, nao todos os summaries.
9. Atualizar relatorio com conclusoes e links/paths dos artefatos, nao colar
   logs brutos. Logs grandes permanecem em `artifacts/testlogs/...`.
10. Antes de responder ao Felipe, rodar verificacoes curtas: sync vazio, cleanup
    ROS, `git diff --stat`/status e existencia dos bundles esperados.

Anti-padroes que causaram compactacoes prematuras em 2026-05-11:

- ler cinco ou mais `99-summary.txt` completos no mesmo turno;
- usar `grep`/`bash` que retorna dezenas de milhares de caracteres;
- fazer `webfetch` de codigo-fonte grande no meio de uma sessao de experimento;
- deixar o agente reanalisar todos os logs brutos antes de fechar uma resposta;
- misturar execucao de bateria, reanalise profunda e documentacao no mesmo
  turno sem checkpoints.

Quando uma analise profunda for necessaria, abrir uma fase separada depois da
bateria, preferencialmente com subagente `tcc-context`/`explore` e contexto
curado. O orquestrador deve preservar no chat apenas a decisao operacional:
qual hipotese foi testada, qual run confirmou/refutou, e qual proximo passo.

## Sincronizacao obrigatoria de artefatos

`artifacts/` e ignorado pelo Git. Portanto, depois de qualquer rodada real no
`raspi` — teste, validacao, debug, troca de branch/worktree ou fechamento de
sessao — sincronizar explicitamente os artefatos para o repo canonico no `talus`.
Isso e obrigatorio porque os agentes normalmente analisam e documentam a partir
do `talus`, enquanto os logs e bancos nascem no `raspi`.

Fluxo padrao, a partir do `talus`:

```bash
rsync -a raspi:/home/felip/talus-droid/artifacts/testlogs/<YYYY-MM-DD-frente>/ \
  /home/felip/repos/talus-droid/artifacts/testlogs/<YYYY-MM-DD-frente>/
```

Verificacao recomendada depois do sync:

```bash
rsync -ani --delete raspi:/home/felip/talus-droid/artifacts/testlogs/<YYYY-MM-DD-frente>/ \
  /home/felip/repos/talus-droid/artifacts/testlogs/<YYYY-MM-DD-frente>/
```

A verificacao deve sair vazia. Se listar arquivos, ainda ha divergencia entre o
runtime do `raspi` e a copia canonica usada pelos agentes no `talus`.

Quando houver duvida sobre qual lado esta mais recente, tratar o `raspi` como
fonte primaria dos artefatos brutos da rodada, porque e nele que ROS, Kinect,
Arduino, RTAB-Map e os bancos `.db` executaram. O `talus` e a copia canonica para
analise, relatorios e commits.

Antes de atualizar relatorios ou declarar conclusoes, checar:

1. artefatos da rodada existem no `raspi`;
2. `rsync -a raspi:... talus:...` foi executado;
3. `rsync -ani --delete raspi:... talus:...` saiu vazio;
4. o relatorio aponta para o caminho `artifacts/testlogs/...` correto;
5. se houve troca de branch/worktree, `git status --short --branch` foi registrado
   nos hosts relevantes.

## `experiment.yaml`

O `experiment.yaml` registra o contexto estruturado da rodada. Ele deve ser
preenchido antes do teste sempre que possivel e finalizado depois com o resultado.

Template minimo:

```yaml
run_id: 2026-05-01-kinect-validation/raspi-v10-baseline-medium
date: 2026-05-01
operator: felipe
host: raspi
workspace: /home/felip/talus-droid
branch: diag/2026-04-27-kinect-validation
git_commit: <sha>
git_dirty: <true|false>
ros_distro: jazzy
rmw_implementation: rmw_cyclonedds_cpp
ros_domain_id: 42

purpose: Validar e diagnosticar estabilidade RGB-D do Kinect v1 no raspi.
scenario: kinect_rgbd_preflight_investigation

hypothesis:
  summary: "RGB falha por topologia USB/alimentacao/libfreenect/driver, antes de VO/SLAM."
  variable_under_test: "baseline medium, porta USB atual, fonte atual"

hardware:
  kinect: Kinect v1 Xbox NUI
  raspberry_pi: Raspberry Pi 4
  usb_topology: <lsusb/topologia observada>
  power: <fonte/cabo/hub>
  powered_hub: <true|false>
  notes: <observacoes fisicas>

software:
  driver: kinect_ros2_node unified
  point_cloud: disabled
  video_resolution: medium
  invalidated_paths:
    - FREENECT_RESOLUTION_LOW + FREENECT_VIDEO_RGB

commands:
  - ros2 run talus_base talus_kinect_validate preflight --artifact-root <run-root>
  - ros2 run talus_base talus_kinect_validate isolated --rounds 10 --artifact-root <run-root>

acceptance:
  preflight_ready: "RGB e depth entregam amostra real, USB presente, cleanup OK"
  stability_ideal: "10/10 PASS"
  stability_minimum_to_consider_next_layer: ">= 8/10 PASS"
  block_next_layers_if: "RGB_TIMEOUT dominante, KINECT_OPEN_FAIL, USB_BUSY ou USB_MISSING"

result:
  pass: null
  rgb_timeout: null
  depth_timeout: null
  kinect_open_fail: null
  usb_busy: null
  usb_missing: null
  decision: pending
```

## `notes.md`

O `notes.md` guarda a leitura humana da rodada. Ele deve explicar a hipotese, o
que mudou, o resultado e a proxima decisao.

Template minimo:

```markdown
# raspi-v10-baseline-medium

## Objetivo

Validar/investigar o funcionamento RGB-D simultaneo do Kinect no `raspi` usando baseline medium.

## Hipotese

A falha dominante de RGB ocorre antes de VO/SLAM, possivelmente em USB, alimentacao, topologia, `libfreenect` ou driver.

## Condicao testada

- Porta USB:
- Fonte/cabo/hub:
- Branch/commit:
- Driver:

## Resultado

- PASS: X/N
- RGB_TIMEOUT: Y/N
- DEPTH_TIMEOUT: Z/N
- KINECT_OPEN_FAIL: W/N
- USB_BUSY/USB_MISSING:

## Evidencia principal

- Artifact root: `artifacts/testlogs/...`
- Logs relevantes:
- Topologia USB:

## Decisao

- [ ] Kinect suficientemente estavel para proxima etapa
- [ ] Manter bloqueio em Kinect/USB/libfreenect
- [ ] Repetir com nova condicao fisica
- [ ] Alterar driver/fork e repetir

## Proxima hipotese

...
```

## Fluxo para a frente Kinect

### Definicao de preflight

Neste projeto, **preflight** e o teste minimo de prontidao do Kinect antes de
qualquer etapa superior.

Ele verifica que o driver unificado sobe no `raspi`, os topicos esperados
aparecem, RGB e depth entregam pelo menos uma mensagem real, o USB continua
presente e o cleanup nao deixa processos relevantes vivos.

O preflight e usado de duas formas:

- se a meta e testar VO/SLAM, falha no preflight bloqueia a etapa superior;
- se a meta e investigar o Kinect, falha no preflight e resultado valido e deve
  ser registrada no run bundle.

### Sequencia recomendada

1. Criar o run bundle com `experiment.yaml` e `notes.md`.
2. Registrar estado inicial: branch, commit, dirty state, topologia USB,
   fonte/cabo/hub e observacoes fisicas.
3. Rodar `preflight` com `--artifact-root` apontando para o run bundle.
4. Se falhar, registrar a classificacao e manter a investigacao em
   Kinect/USB/libfreenect/driver.
5. Se passar, rodar `isolated --rounds 10` no mesmo artifact root.
6. Considerar camadas superiores apenas com estabilidade repetivel, idealmente
   `10/10 PASS` e no minimo `>= 8/10 PASS` para investigacao controlada.

## Pos-processamento, visualizacao e figuras

Depois de uma bateria de testes, separar claramente coleta, analise, visualizacao
e publicacao:

```text
raspi:/home/felip/talus-droid/artifacts/testlogs
  -> talus:/home/felip/repos/talus-droid/artifacts/testlogs
  -> aiquitude:/home/felip/repos/talus-droid/artifacts/testlogs
  -> aiquitude:/home/felip/repos/talus-droid/artifacts/figures
  -> talus:/home/felip/repos/tcc-monografia/figuras
```

Papeis:

- `raspi`: coleta real com hardware. Nao usar como lugar principal para analise
  longa, figuras finais ou commits.
- `talus`: repositorio canonico, relatorios, scripts versionados, revisao de
  diff e commits. Artefatos brutos entram por `rsync`, nao por Git.
- `aiquitude`: host GUI para abrir DBs, PlotJuggler, RViz/rqt quando necessario,
  e gerar/revisar figuras. O checkout local e apoio operacional, nao fonte
  silenciosa de verdade.
- `tcc-monografia`: publicacao final. Recebe copias das figuras aprovadas em
  `figuras/`; o LaTeX nao deve referenciar caminhos de `talus-droid`.

Scripts reutilizaveis de pos-processamento devem ficar versionados fora de
`artifacts/`. O fluxo atual de figuras fica em:

```text
scripts/analysis/figures/generate_vo_floor_figures.py
scripts/analysis/figures/figure_style_unipampa.py
scripts/analysis/figures/presets/<data-frente>.json
```

Diretorios datados em `artifacts/figures/<data-frente>/` sao saida de execucao:
PNG/PDF/SVG, CSVs derivados, tabelas e README do lote. Eles podem conter helpers
historicos de uma rodada, mas nao devem ser a unica copia do metodo usado para
gerar figuras reaproveitaveis.

O fluxo de geracao de figuras deve ter dois passos distintos:

1. gerar a saida tecnica em `talus-droid/artifacts/figures/<data-frente>/`;
2. exportar explicitamente apenas as figuras aprovadas para
   `tcc-monografia/figuras/`, mantendo nomes estaveis usados no LaTeX.

Para comparacao visual no `aiquitude`, nao usar `rsync` quando a intencao for
preservar versoes anteriores no mesmo diretorio. Use o publisher versionado:

```text
scripts/analysis/figures/publish_figures_to_aiquitude.py
```

Ele consulta o destino por SSH e copia por SCP com sufixos estilo Windows:

```text
figura.png -> figura_(1).png -> figura_(2).png
```

Assim, o diretorio GUI no `aiquitude` pode manter a versao antiga, a primeira
regeneracao e ajustes incrementais para comparacao lado a lado. Para espelhamento
fiel de artefatos brutos entre hosts, continuar usando `rsync`.

Para RTAB-Map, DBs como `rtabmap.db` devem ser abertos no `aiquitude` com
`rtabmap-databaseViewer` em uma sessao grafica. Capturas de tela do viewer sao
parte semi-manual do fluxo: enquadrar mapa/grafo/point cloud, esconder paineis de
texto quando poluirem a figura, e colocar metricas como nos/features/qualidade em
caption, tabela ou texto separado. Sempre deixar claro que trajetorias e mapas de
VO/RTAB-Map sem referencia externa mostram consistencia/comportamento estimado,
nao erro absoluto.

## Tratamento de artefatos antigos

O padrao acima vale para os testes futuros. Para artefatos antigos, a politica
inicial e **manter os caminhos existentes** e adicionar metadados apenas aos runs
que continuam relevantes para a narrativa tecnica.

Antes de mover, compactar ou apagar qualquer artefato:

1. inventariar origem e destino;
2. verificar links existentes em `docs/reports/`;
3. preservar as evidencias usadas para decisoes tecnicas;
4. pedir confirmacao explicita.

## Uso de Obsidian e GitHub Projects

- Obsidian pode funcionar como caderno auxiliar e índice para a monografia,
  apontando para run-id, commit, relatório versionado e artifact root.
- Issues do Talus-Droid e o
  [Project técnico](https://github.com/users/felipedruzian/projects/10) devem
  controlar tarefas e decisões pendentes; o
  [Project acadêmico](https://github.com/users/felipedruzian/projects/11) recebe
  os vínculos necessários para a monografia.
- O cache Obsidian de 23/07/2026 é um snapshot histórico imutável, não um
  backlog. Não usar `/trello-sync` nem criar cards no Trello.
- Nenhuma dessas superfícies deve ser fonte primária dos dados brutos.

## Regra de bloqueio historica

Esta regra valeu durante a frente Kinect. Enquanto o Kinect RGB-D nao estiver estavel, manter bloqueados:

- `odom_test` como validacao de VO;
- RTAB-Map;
- SLAM;
- conclusoes de estabilidade de navegacao.

Falhas como `RGB_TIMEOUT`, `KINECT_OPEN_FAIL`, `USB_BUSY` ou `USB_MISSING` devem
ser classificadas como frente Kinect/USB/libfreenect/driver ate que haja
evidencia repetivel em contrario. A partir do checkpoint 2026-05-10, a regra
pratica e: se RGB-D, IMU e TF estatico passam, seguir para VO/RTAB-Map; se
falharem, abrir nova rodada Kinect como regressao com run bundle proprio.
