# Talus-Droid Agent Context

Contexto repo-local para agentes que atuarem neste repositorio.

## Leitura obrigatoria

Antes de mudancas relevantes, combinar:

- [README.md](/home/felip/repos/talus-droid/README.md)
- [docs/INSTALL-GUIDE.md](/home/felip/repos/talus-droid/docs/INSTALL-GUIDE.md)
- [docs/HOSTS-CONTEXT.md](/home/felip/repos/talus-droid/docs/HOSTS-CONTEXT.md)
- [docs/diagnostics/raspi-experiment-flow.md](/home/felip/repos/talus-droid/docs/diagnostics/raspi-experiment-flow.md)
- `/home/felip/.codex/memories/HOSTS-AND-WORKSPACES.md`

## Papel de cada arquivo

- `README.md`: apresentacao geral do projeto e do repositorio para leitura humana, inclusive no GitHub
- `docs/INSTALL-GUIDE.md`: setup, build e bring-up operacional
- `docs/HOSTS-CONTEXT.md`: fatos de hosts, runtime, remotos e caminhos canonicos do Talus-Droid
- `docs/diagnostics/raspi-experiment-flow.md`: padrao de run bundles e sincronizacao obrigatoria de artefatos `raspi -> talus`
- memoria global em `~/.codex/memories`: contexto mais amplo, compartilhado entre repositorios e sessoes

## Escopo do projeto

Talus-Droid e a base pratica do TCC para um robo de servico/domestico com:

- Raspberry Pi como computador principal
- Arduino Nano no controle de baixo nivel
- ROS 2 Jazzy como middleware
- Kinect v1 como sensor RGB-D
- joystick USB para teleop

## Estado atual confirmado

- repo canonico no `talus`: `/home/felip/repos/talus-droid`
- runtime oficial no `raspi`: `/home/felip/talus-droid`
- clone canônico do fork Kinect no `talus`: `/home/felip/repos/KinectV1-Ros2`
- `~/talus-droid/src/KinectV1-Ros2` no `raspi` e checkout real do fork, nao symlink
- `talus-droid.repos` fixa o fork Kinect por SHA completo e
  `scripts/check-kinect-source` valida o checkout de runtime sem alterá-lo
- ROS 2 Jazzy, `rmw_cyclonedds_cpp` e `ROS_DOMAIN_ID=42` estao em uso
- `talus_base` e pacote ROS 2 Python instalavel
- `talus_bringup` concentra bring-up de base, IMU, Kinect, teleop e SLAM/VO
- bridge e firmware foram realinhados para contrato serial unico com `PING/PONG`, `DRV`, `IMU`, `ENC` opcional e `BEEP`
- checkpoint 2026-05-10: `kinect-validation` foi encerrada como bloqueio principal apos corrigir GND incorreto entre Arduino/Raspberry Pi; hipoteses USB/libfreenect/VL805 foram rebaixadas sem nova evidencia
- RGB-D simultaneo, TF estatico da camera/IMU e VO curta no chao foram destravados; v73 validou `/rtabmap/odom` e `odom -> base_link` com `approx_sync_max_interval:=0.05`
- Hall/encoder esquerdo esta incompleto; `ENC`/wheel odom nao deve alimentar VO ate manutencao posterior
- VO/RTAB-Map no chao evoluiu para baseline de micro-mapeamento com luz ligada,
  topicos raw locais, `approx_sync_max_interval:=0.025`, `wait_imu_to_init:=true`
  e wheel odom fora do pipeline; v157/v158 validaram avanco real com DB util apos
  calibrar deadband de motor
- motores podem ser usados como atuadores open-loop via `/cmd_vel`; frente visual
  no conjunto atual usa `linear.x < 0`; `linear.x=-0.24` e o comando curto
  recomendado para VO no chao, e `linear.x=-0.28` fica reservado para caminho livre
- o yaw inicial do RTAB-Map com `wait_imu_to_init=true` e heading arbitrario da IMU
  sem magnetometro; medir drift depois da primeira amostra real de `/rtabmap/odom`
- checkpoint 2026-05-21: v166 confirmou VO/RTAB-Map estavel parado; v167/v168
  mostraram avanco curto util mas intermitente; v172 confirmou `linear.x=-0.24`
  como microdeslocamento motor-only quase simetrico; v175 indicou
  `angular.z=3.0` por ~0.7 s como baseline curto de giro parado
- `rqt`/`rqt_image_view` funcionam melhor que RViz para imagem remota; RViz/Foxglove/PlotJuggler devem rodar no notebook/`aiquitude` quando necessarios

## Cuidados atuais

### Bridge e firmware

- [serial_bridge.py](/home/felip/repos/talus-droid/src/talus_base/talus_base/serial_bridge.py) e [arduino-nano.ino](/home/felip/repos/talus-droid/firmware/arduino-nano/arduino-nano.ino) precisam permanecer alinhados ao mesmo protocolo serial
- manter `serial_bridge.py` e firmware alinhados antes de qualquer teste de motor
- `ENC` e wheel odom estao incompletos por causa do Hall/encoder esquerdo; nao usar como fonte de odometria em VO/RTAB-Map por enquanto

### Kinect, VO e rede

- `kinect-validation` esta fechada como bloqueio principal; nova falha RGB-D deve ser tratada como regressao/nova hipotese com run bundle proprio
- o fork `KinectV1-Ros2` ja usa `image_transport`
- os transportes comprimidos foram recuperados via plugins ROS, nao via codigo customizado no fork
- o RViz nao e o cliente preferido para imagem comprimida remota; usar `rqt` para imagem e RViz para 3D, `TF` e mapa
- para VO/RTAB-Map no chao, usar topicos raw locais no `raspi`; baseline atual de
  micro-mapeamento e `approx_sync_max_interval:=0.025` com luz ligada e
  `wait_imu_to_init:=true`

### RTAB-Map

- o pipeline em teste deve usar topicos raw locais no `raspi`: `/image_raw`, `/depth/image_raw`, `/camera_info`, `/imu/data`
- nao tratar `/image_raw/compressed` e `/depth/image_raw/zstd` como entrada oficial do RTAB-Map nesta fase
- houve experimento preliminar com esses transportes que gerou warnings de sincronizacao e spam de `VWDictionary.cpp::addWordRef()`
- a frente atual tem DBs uteis em micro-movimentos; ainda nao chamar de SLAM
  robusto/navegacao autonoma. Consolidar continuidade de `/rtabmap/odom`,
  `odom -> base_link`, `map -> odom` e `map -> base_link` em trajetorias curtas

## Prioridades do momento

1. documentar conclusoes duraveis das baterias v121-v160 e usar v157/v158 como
   principais candidatos de micro-mapeamento com motores ajustados
2. consolidar VO/RTAB-Map no chao com `approx_sync_max_interval:=0.025`, luz
   ligada, `wait_imu_to_init:=true`, `linear.x=-0.24` e monitor continuo de TF/odom
3. manter wheel odom fora do pipeline ate corrigir Hall/encoder esquerdo
4. sincronizar artefatos `raspi -> talus` com `rsync` ao fim de toda rodada e verificar com `rsync -ani --delete`
5. usar prewarm/retry do Kinect antes de contar o primeiro run de uma bateria
   longa como evidencia, pois v161 falhou na primeira abertura apos longo idle
6. evitar giros puros longos como evidencia principal; v160 foi invalidado por
   contato com sofa/intervencao manual e deve ser tratado como run contaminado


## Artefatos, remotos e worktrees

- `artifacts/` e ignorado pelo Git; artefatos brutos nascem no `raspi` e precisam ser sincronizados para o `talus` antes de qualquer analise/relatorio/commit.
- Padrao de sync: `rsync -a raspi:/home/felip/talus-droid/artifacts/testlogs/<frente>/ /home/felip/repos/talus-droid/artifacts/testlogs/<frente>/`.
- Verificacao obrigatoria: `rsync -ani --delete raspi:/home/felip/talus-droid/artifacts/testlogs/<frente>/ /home/felip/repos/talus-droid/artifacts/testlogs/<frente>/` deve sair vazia.
- `origin` canonico: `git@github.com:felipedruzian/talus-droid.git`.
- O `raspi` deve ser mantido em fast-forward a partir do remoto; evitar commits locais nele salvo emergencia operacional.
- Worktrees isoladas devem ficar no `talus` em `/home/felip/repos/_worktrees/talus-droid/<slug>`; nao criar worktrees permanentes no runtime do `raspi`.
- Mudanças do driver Kinect pertencem ao fork `/home/felip/repos/KinectV1-Ros2`,
  com worktrees em `/home/felip/repos/_worktrees/KinectV1-Ros2/<slug>`; depois da
  validação no `raspi`, fixar o commit resultante em `talus-droid.repos`.
- `~/talus-droid/src/KinectV1-Ros2` no `raspi` é checkout de build/runtime, não
  clone canônico para desenvolvimento recorrente.
- Não restaurar patches mutantes no runtime; toda correção pertence primeiro ao
  fork e só entra no Talus-Droid pela atualização intencional do SHA fixado.
- `.opencode/`, caches e artefatos locais de agentes/harnesses nao devem ser commitados.

## TCC / GitHub Projects

- A fonte canônica das tarefas técnicas do TCC2 é o
  [Project Talus-Droid](https://github.com/users/felipedruzian/projects/10),
  organizado a partir das issues deste repositório.
- O [Project TCC Monografia](https://github.com/users/felipedruzian/projects/11)
  acompanha a frente acadêmica e deve ser vinculado quando uma entrega depender
  do trabalho técnico do robô.
- `/home/felip/repos/TCC-KANBAN.md` permanece somente como registro histórico da
  migração anterior.
- O cache `/home/felip/syncthing/vault/10 Projetos/TCC Talus-Droid/TCC2-Kanban.md`
  é um snapshot histórico imutável de 23/07/2026, não um backlog vivo.
- Não usar `/trello-sync` nem criar cards no Trello. Novas pendências técnicas
  devem virar issues neste repositório; pendências estritamente acadêmicas
  pertencem ao repositório `tcc-monografia`.

## Skills e agentes

- Para contexto TCC/Talus-Droid, usar a skill/subagente `tcc-context` antes de planejar frentes grandes.
- Para planejamento, consultar as issues e os GitHub Projects canônicos; não
  editar o cache histórico do Obsidian como fonte primária.
- Para debugging de falhas de VO/Kinect/base, seguir investigacao por evidencia e manter run bundles sincronizados.
- Ao terminar testes ou trocar branch/worktree, registrar estado Git e sincronizar artefatos antes de concluir.

## Fora do escopo imediato

- grandes refactors alem do necessario para estabilizar serial + Kinect + SLAM minimo
- integrar a monografia `.tex` ao repositorio antes de fechar melhor a frente tecnica atual
