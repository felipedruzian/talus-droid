# Talus-Droid — Hosts Context

Contexto de hosts e runtime especifico deste projeto. Este arquivo complementa a memoria global em `/home/felip/.codex/memories/HOSTS-AND-WORKSPACES.md`.

Nao usar este arquivo para roadmap do projeto. Ele deve registrar apenas fatos operacionais relevantes para Talus-Droid.

## Hosts

### Referencia rapida de caminhos por host

Use esta tabela para evitar confundir fonte canonica, runtime e artefatos:

| Host | Caminho | Papel | Observacao |
|---|---|---|---|
| `talus` | `/home/felip/repos/talus-droid` | repo canonico Git, documentacao, relatorios e analise | commits e PRs devem partir daqui; nao e runtime de hardware |
| `talus` | `/home/felip/repos/KinectV1-Ros2` | clone canônico do fork do driver Kinect | branches e commits do driver partem daqui |
| `raspi` | `/home/felip/talus-droid` | workspace oficial de execucao ROS/hardware | Kinect, Arduino, motores, IMU, joystick, RTAB-Map e artefatos nascem aqui |
| `talus` | `/home/felip/repos/_worktrees/talus-droid/<slug>` | worktrees opcionais para codigo/docs/config isolados | nao substitui o runtime do `raspi` |
| `talus` | `/home/felip/repos/_worktrees/KinectV1-Ros2/<slug>` | worktrees do fork Kinect | nao substitui o checkout do driver no runtime |
| `aiquitude` | `/home/felip/repos/talus-droid` quando existir checkout local | apoio com GUI, revisao e visualizacao | usar para `rqt`, RViz2, Foxglove/PlotJuggler quando necessario |

Regra operacional: comandos ROS que acessam hardware real rodam no `raspi` em `/home/felip/talus-droid`; documentacao e commits rodam no `talus` em `/home/felip/repos/talus-droid`. Como `artifacts/` e ignorado pelo Git, artefatos gerados no `raspi` devem ser sincronizados por `rsync` para o repo canonico sob `artifacts/testlogs/...` antes de qualquer analise, relatorio, fechamento de rodada ou troca de branch/worktree. Apos o sync, validar com `rsync -ani --delete` ate a comparacao sair vazia.

### Fluxo canonico de artefatos, figuras e monografia

Use esta regra curta para nao confundir os mesmos repositorios em hosts diferentes:

```text
raspi coleta -> talus organiza/versiona -> aiquitude visualiza/gera -> tcc-monografia publica
```

Fluxo recomendado:

1. **Coleta real no `raspi`**: testes com hardware nascem em
   `/home/felip/talus-droid/artifacts/testlogs/<data-frente>/<run>/`.
   Este e o unico runtime oficial para Kinect, motores, IMU, Arduino e
   RTAB-Map com sensor real.
2. **Sync bruto para o `talus`**: copiar os run bundles por `rsync` para
   `/home/felip/repos/talus-droid/artifacts/testlogs/...` e validar com
   `rsync -ani --delete`. O `talus` e a referencia organizada para analise,
   relatorios e commits, mas `artifacts/` continua fora do Git.
3. **Metodo versionado no `talus-droid`**: scripts reutilizaveis de analise e
   presets de figuras ficam em diretorios versionados, hoje em
   `scripts/analysis/figures/` e `scripts/analysis/figures/presets/`, nao dentro
   de um diretorio datado de `artifacts/figures/`.
4. **Visualizacao e geracao no `aiquitude`**: o checkout local
   `/home/felip/repos/talus-droid` no `aiquitude` deve receber codigo por Git e
   artefatos por `rsync`. Por ter monitor/GUI, o `aiquitude` e o host preferido
   para `rtabmap-databaseViewer`, `rtabmap-export`, `evo_traj`, PlotJuggler,
   Matplotlib e revisao visual de PNG/PDF/SVG.
5. **Saida tecnica de figuras**: figuras geradas ou revisadas ficam em
   `/home/felip/repos/talus-droid/artifacts/figures/<data-frente>/` no host onde
   foram produzidas, normalmente o `aiquitude`, e devem ser sincronizadas de
   volta para o `talus` quando forem usadas em relatorios ou nova documentacao.
6. **Publicacao na monografia**: somente as figuras aprovadas devem ser copiadas
   explicitamente para `/home/felip/repos/tcc-monografia/figuras/`. O LaTeX nao
   deve apontar para caminhos de `talus-droid`, pois isso quebra Overleaf e
   revisoes fora do host local.

Evite tratar o checkout do `aiquitude` como fonte silenciosa de verdade. Se um
script, preset ou documento for criado la durante uma sessao GUI, ele deve ser
trazido de volta ao fluxo normal de Git no `talus` antes de virar referencia
para outros agentes.


## Nota de nomenclatura

O nome "Talus" tem dois usos historicos que podem causar confusao:

- `talus`: PC/homeserver da sala, associado ao ecossistema pessoal e ao repositorio `talus-core`.
- `talus-droid`: este repositorio/projeto do robo, originalmente pensado como o corpo fisico do assistente pessoal Talus.

Neste repositorio, quando a documentacao falar em validacao de hardware do robo, o host autoritativo e o `raspi`. O host `talus` pode ser usado como apoio de desenvolvimento, build e testes sem hardware, mas nao substitui o `raspi` para Kinect, Arduino, joystick, motores ou SLAM com sensor real.

Manter o nome atual por enquanto. Se a ambiguidade continuar atrapalhando, opcoes futuras sao renomear o robo, o repositorio, ou padronizar um nome operacional distinto para o corpo fisico.

### Notebook operador

- host observado: `aiquitude`
- sistema: Linux Mint 22.3
- repositorio local observado: `/home/felip/repos/talus-droid` quando houver checkout local
- papel: SSH, revisao, consumo remoto de topicos ROS e visualizacao
- ROS 2 Jazzy instalado
- `rviz2` e `rqt` disponiveis
- stack de visualizacao/figuras observada: wrappers `rtabmap-databaseViewer`,
  `rtabmap` e `rtabmap-export` em `~/.local/bin` apontando para
  `~/.local/opt/rtabmap-jazzy`; `evo_*` em `~/.local/bin` apontando para
  `~/apps/evo-venv`; PlotJuggler via pacote ROS 2 (`ros2 run plotjuggler
  plotjuggler`)

### `talus`

- papel: host principal de desenvolvimento na LAN
- IP observado: `192.168.1.69`
- caminho esperado do repo canonico: `/home/felip/repos/talus-droid`
- deve ser preferido para sessoes de desenvolvimento sem dependencia direta de hardware
- worktrees isoladas devem ficar em `/home/felip/repos/_worktrees/talus-droid/<slug>` quando houver alteracao de codigo/config/documentacao fora da branch atual

### `raspi`

- papel: host embarcado do robo
- sistema: Ubuntu Server 24.04
- IP observado: `192.168.1.19`
- workspace oficial confirmado: `/home/felip/talus-droid`
- este e o unico runtime oficial para testes reais de hardware; nao confundir com `/home/felip/repos/talus-droid` no `talus`
- executa joystick, bridge serial, Kinect, motores, IMU e RTAB-Map
- `arduino-cli` disponivel em `/home/felip/.local/bin/arduino-cli`
- `colcon` disponivel no ambiente ROS
- `~/.bashrc` ja carrega `source /opt/ros/jazzy/setup.bash`, `ROS_DOMAIN_ID=42`, `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` e `PATH="$HOME/.local/bin:$PATH"`

## ROS e workspace

- os hosts usam:
  - `ROS_DOMAIN_ID=42`
  - `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`
- esses exports ja foram adicionados aos `.bashrc` dos hosts
- `/home/felip/talus-droid/install/setup.bash` no `raspi` expoe os pacotes validados do Kinect e da base
- `/home/felip/repos/KinectV1-Ros2` no `talus` é o clone canônico para branches e commits do driver
- `~/talus-droid/src/KinectV1-Ros2` no `raspi` é checkout real de build/runtime, não symlink nem fonte canônica de desenvolvimento
- `talus-droid.repos` fixa o driver por SHA completo; `scripts/check-kinect-source`
  valida o `HEAD` e a árvore limpa sem modificar o checkout

Pacotes confirmados no overlay do `raspi`:

- `kinect_ros2`
- `ros2_kinect_depth`
- `ros2_kinect_led`
- `ros2_kinect_mic_node`
- `ros2_kinect_rgb`
- `ros2_kinect_tilt`
- `talus_base`
- `talus_bringup`

## Validacoes ja feitas

- notebook recebeu `/joy` publicado pelo `raspi`
- notebook observou os topicos raw do Kinect
- via Wi-Fi, os topicos raw ficaram por volta de `4-5 Hz`
- os topicos comprimidos do Kinect foram observados pela rede
- `rqt` no notebook visualizou os topicos comprimidos com fluidez melhor que o RViz
- a bridge serial antiga e o firmware antigo responderam a testes de `cmd_vel`, timeout e reconexao
- a bridge serial empacotada, o firmware novo do Nano e o bringup com joystick foram validados em hardware
- `floor_test` foi validado em bancada e no chao com a base respondendo a `/cmd_vel`
- o novo workspace com `talus_base` e `talus_bringup` ja compilou com `colcon` no `raspi`
- o `arduino-cli` no `raspi` ja recebeu o core `arduino:avr`
- o pipeline headless `base + IMU + Kinect + RTAB-Map` ja subiu com sucesso no `raspi`
- o `odom_test` ja foi validado como smoke test de odometria visual headless

Nota de checkpoint em 2026-05-02: essas validacoes continuam registradas como baseline historico, mas a frente voltou temporariamente para a camada Kinect porque RGB-D simultaneo ficou instavel. A matriz Kinect-only (`raspi-v17-kinect-method-matrix`) mostrou depth OK e RGB/video falhando abaixo ou antes do VO, inclusive com perda no `libfreenect`.

Checkpoint em 2026-05-14: a frente `kinect-validation` foi encerrada como bloqueio principal apos corrigir o jumper de GND que estava no pino fisico `10` (`GPIO15/RXD0`) em vez de GND real. As hipoteses USB/libfreenect/VL805/xHCI ficam rebaixadas sem nova evidencia. RGB-D simultaneo, TF estatico, IMU e VO curta no chao foram destravados. O baseline atual de micro-mapeamento usa luz ligada, topicos raw locais, `approx_sync_max_interval:=0.025`, `wait_imu_to_init:=true`, wheel odom fora e avancos curtos com `linear.x=-0.24`; ver `docs/reports/2026-04-27-kinect-validation.md`, `docs/reports/2026-05-10-motor-validation.md` e `docs/reports/2026-05-10-vo-floor-validation.md`.

## Transporte de imagem

- o fork `KinectV1-Ros2` ja usa `image_transport`
- os plugins de `image_transport` ja foram instalados no `raspi`
- o `raspi` passou a expor topicos como:
  - `/image_raw/compressed`
  - `/depth/image_raw/compressedDepth`
  - `/image_raw/zstd`
  - `/depth/image_raw/zstd`
- para visualizacao remota, usar preferencialmente:
  - `rqt` para imagem
  - RViz para `TF`, `PointCloud2` e mapa
- a point cloud `/points` foi medida como muito pesada para uso remoto constante e nao deve ser tratada como entrada padrao do pipeline de SLAM neste momento

## Base serial atual

- a implementacao em desenvolvimento usa o pacote ROS `talus_base`
- o bring-up padrao de teleop usa `talus_bringup`
- o script operacional principal no `raspi` passa a ser `~/talus-droid/scripts/talus-up`
- o perfil principal para testes de chao e `floor_test`
- o perfil `odom_test` passa a ser o smoke test headless de odometria visual
- o startup opt-in fica modelado por `~/talus-droid/systemd/talus-bringup.service`
- o teleop por joystick fica separado em `~/talus-droid/systemd/talus-teleop.service`, acionado no hotplug por `~/talus-droid/udev/99-talus-teleop.rules` quando aparece `/dev/input/js*`
- o arquivo de toggles do service fica em `~/talus-droid/systemd/talus-bringup.env`
- o service atual no `raspi` injeta `ROS_DOMAIN_ID=42` e `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` via `talus-bringup.env`
- o bringup principal deve ficar ativo em `floor_test`, com `enable_kinect=true` e `enable_teleop=false`; se o controle estiver ligado, `talus-teleop.service` sobe `joy_node` e `teleop_twist_joy` separadamente
- o sketch oficial do Nano fica em `~/talus-droid/firmware/arduino-nano/arduino-nano.ino`
- o contrato serial alvo atual entre Pi e Nano e:
  - `PING`
  - `PONG <fw_version> IMU_OK=<0|1>`
  - `DRV <left_pwm> <right_pwm>`
  - `IMU <ax> <ay> <az> <gx> <gy> <gz>`
  - `ENC <left_ticks> <right_ticks>` opcional
  - `HORN <0|1>` opcional
  - `BEEP <pattern_id>`
  - `ERR <code> <detail>`
- buzzer do Nano ligado em `D11`
- o Hall/encoder esquerdo esta incompleto; `ENC`/wheel odom nao deve ser usado como insumo de VO ate manutencao posterior
- a IMU crua sai em `/imu/raw` e `/imu/data_raw`
- a IMU filtrada alvo do bringup sai em `/imu/data`
- os frames estaticos agora ficam centralizados em `src/talus_bringup/config/frames.yaml`
- os offsets reais de `base_link -> imu_link` e `base_link -> camera_link` ainda precisam ser medidos
- a primeira estimativa levantada para o `frames.yaml` passou a ser:
  - `imu.xyz = [-0.07, -0.03, 0.01]`
  - `imu.rpy = [0.0, 0.0, 3.14159265359]`
  - `camera_mount.xyz = [0.13, 0.0, 0.08]`
- os frames opticos do Kinect ficam em `kinect_rgb_optical_frame` e `kinect_depth_optical_frame`
- o `yaw` da IMU filtrada nao deve ser tratado como heading absoluto, porque o sensor atual nao tem magnetometro
- o service `talus-bringup.service` ja sobe no boot, mas os testes operacionais mais recentes foram feitos manualmente com `scripts/talus-up`
- os testes reais no `raspi` devem usar run bundles conforme `docs/diagnostics/raspi-experiment-flow.md`, com `experiment.yaml`, `notes.md` e subpastas do runner em `artifacts/testlogs/...`
- o `talus` e headless; visualizacao com `rqt`, RViz2, Foxglove ou PlotJuggler deve ser feita no `aiquitude`/notebook com GUI quando necessaria

## RTAB-Map

- o fluxo oficial em teste continua sendo RTAB-Map no `raspi` e observacao remota no notebook
- a referencia atual para alimentar o RTAB-Map continua sendo:
  - `/image_raw`
  - `/depth/image_raw`
  - `/camera_info`
- o bringup atual privilegia `kinect_ros2_node` com point cloud desligada por patch/CLI; o modo modular ficou apenas experimental
- o modo `modular` falhou em hardware real com `LIBUSB_ERROR_BUSY`, entao o caminho operacional atual e o driver unificado
- alterações do driver devem ser integradas no fork `KinectV1-Ros2`, validadas no
  `raspi` e fixadas por SHA em `talus-droid.repos`; não manter patches exclusivos
  no checkout de runtime
- a frente `kinect-validation` foi fechada em 2026-05-10 apos correcao do GND incorreto; novas falhas Kinect devem ser tratadas como regressao ou nova hipotese, nao como bloqueio ja assumido
- a matriz Kinect-only `raspi-v17-kinect-method-matrix` permanece como historico diagnostico, mas nao representa mais a causa operacional dominante apos a correcao do GND
- o perfil `slam` nao deve ser tratado como bringup completo sozinho; a referencia operacional atual e subir `floor_test` e depois `slam`
- o `odom_test` sem `rgbd_sync` ficou mais estavel que a variante com `rgbd_sync=true` nos testes preliminares
- nos testes de chao mais recentes, o baseline de VO/RTAB-Map migrou de
  `approx_sync_max_interval:=0.03` para `0.025` com luz ligada e
  `wait_imu_to_init:=true`; o heading inicial da IMU nao e heading absoluto
- os melhores candidatos recentes para micro-mapeamento com motores ajustados sao
  os runs `v157` e `v158`; `v160` deve ser tratado como contaminado por contato
  com sofa/intervencao manual
- houve teste preliminar com inscricoes em `/image_raw/compressed` e `/depth/image_raw/zstd`
- nesse experimento apareceram:
  - warnings de `Did not receive data since 5 seconds`
  - indicios de problemas de sincronizacao
  - spam de `VWDictionary.cpp::addWordRef()`
- os relatorios atuais relevantes ficam em `docs/reports/2026-04-27-kinect-validation.md`, `docs/reports/2026-05-10-motor-validation.md` e `docs/reports/2026-05-10-vo-floor-validation.md`

## Rede observada no `raspi`

- `eth0` estava `down`
- `wlan0` estava `up`
- o link Wi-Fi mostrou baixa qualidade e muitos retries
- a lentidao do SSH no `raspi` foi majoritariamente problema de rede sem fio
