# Motor validation suspenso/chao — 2026-05-10 a 2026-05-14

## Escopo

Relatorio das baterias usadas para validar a base como atuador e separar o estado
dos motores/encoders da frente de VO/RTAB-Map. A primeira bateria estava suspensa,
com autorizacao explicita para acionar motores; as baterias seguintes rodaram no
chao para caracterizar encoder, sentido fisico e deadband. A odometria propria do
Arduino nao foi usada como insumo de VO, porque a leitura dos Hall/encoders ainda
nao tem confiabilidade suficiente para alimentar wheel odom.

Artefatos:

- `artifacts/testlogs/2026-05-10-motor-validation/raspi-v66-suspended-forward-pulse/`
- `artifacts/testlogs/2026-05-10-motor-validation/raspi-v67-suspended-stronger-forward-debug/`
- `artifacts/testlogs/2026-05-10-motor-validation/raspi-v68-suspended-direct-serial-wheel-isolation/`

## Contexto operacional

A bridge serial conectou em `/dev/ttyUSB0 @ 115200` com firmware `talus-base-serial-0.1.0` e `IMU_OK=1`. A IMU permaneceu em torno de 50 Hz nas rodadas em que foi medida. O firmware publica `ENC <left_ticks> <right_ticks>`, mas os ticks nao devem ser tratados como odometria confiavel enquanto o Hall esquerdo estiver pendente.

O mapeamento da bridge para PWM usa `v_max=0.50` e `pwm_max=255`. Portanto comandos baixos geram PWM baixo:

- `linear.x=0.06` -> aproximadamente PWM 30;
- `linear.x=0.08` -> aproximadamente PWM 40;
- `linear.x=0.10` -> aproximadamente PWM 51;
- `linear.x=0.12` -> aproximadamente PWM 61;
- `linear.x=0.25` -> aproximadamente PWM 127.

Isso explica por que pulsos baixos, especialmente no chao, podem nao gerar movimento perceptivel mesmo com o caminho de comando funcionando.

## Resultados

| Run | Comando | Evidencia | Leitura |
|---|---|---|---|
| v66 | `/cmd_vel linear.x=0.06` suspenso | ticks antes `L=0 R=0`; depois `L=0 R=0` | comando provavelmente abaixo do deadband mecanico/driver; nao valida movimento |
| v67 | `/cmd_vel linear.x=0.25` suspenso | ticks antes `L=0 R=0`; depois `L=0 R=13` | caminho `/cmd_vel -> bridge -> Arduino -> lado direito` respondeu |
| v68 | serial direto `DRV` por canal | `left_only_pos`: delta `L=0 R=0`; `right_only_pos`: delta `L=0 R=3`; `both_pos`: delta `L=0 R=8`; `both_neg`: delta `L=0 R=4` | lado direito conta; lado esquerdo nao conta; problema do Hall/encoder esquerdo fica abaixo do ROS |

## Conclusao

A frente de motores nao bloqueia a VO RGB-D. Os motores podem ser usados como atuadores open-loop via `/cmd_vel`, mas a odometria da base nao deve ser usada nos testes atuais. A leitura correta e:

- IMU da base: usavel;
- `/cmd_vel`: caminho exercitado e confirmado pelo lado direito em v67/v68;
- encoder/Hall esquerdo: pendente, fora da prioridade imediata;
- wheel odom: incompleta, nao usada para VO.

Para validar movimento perceptivel no chao, usar pulsos mais fortes/longos do que os da primeira bateria de VO, sempre com parada explicita. Para VO, continuar ignorando `ENC` ate a manutencao do Hall esquerdo.

## Checkpoint de encoder no chao — 2026-05-11

Rodadas adicionais no chao (`raspi-v78` a `raspi-v85`) mostraram que o encoder
esquerdo nao esta morto. Ambos os canais contam ticks, mas a confiabilidade ainda
nao e suficiente para alimentar wheel odom em VO/RTAB-Map.

Pontos duraveis:

- `raspi-v79` confirmou assimetria em `/cmd_vel` reto: total `L=47`, `R=61`
  (`L/R=0.77`).
- `raspi-v80` confirmou que o sinal visual esta invertido no conjunto atual:
  `linear.x > 0` fez o robo dar re; operacionalmente, frente visual deve usar
  `linear.x < 0` ate correcao posterior de firmware/bridge/montagem.
- `raspi-v81` a `raspi-v85` usaram runner persistente `rclpy` e pulsos mais
  longos; os resultados via ROS variaram de `L/R=0.75` a `0.916`, com uma rodada
  (`v81`) marcada por reconexao serial e portanto evidencia mais fraca.
- `raspi-v84`, com `DRV` direto na serial e sem ROS bridge, mediu `L=46`, `R=47`
  (`L/R=0.979`). Esta e a melhor evidencia de que firmware/contadores conseguem
  ler ambos os canais quase igualmente sob comando direto.

Leitura operacional: a hipotese de encoder esquerdo totalmente morto foi
rebaixada. O problema remanescente provavelmente envolve alinhamento mecanico dos
Hall/imas, atrito/carga/tracao das rodas e/ou efeitos do caminho ROS/bridge sob
determinadas condicoes. A manutencao futura deve aproximar/alinhar sensores e
imas e depois repetir a bateria direta serial + ROS. Ate la, `ENC` segue fora do
pipeline de VO/RTAB-Map; os motores devem ser usados como atuadores open-loop.

## Deadband no chao — 2026-05-14

Artefatos:

- `artifacts/testlogs/2026-05-14-motor-deadband-validation/raspi-v151-floor-forward-deadband-lin012/`
- `artifacts/testlogs/2026-05-14-motor-deadband-validation/raspi-v152-floor-forward-deadband-lin016/`
- `artifacts/testlogs/2026-05-14-motor-deadband-validation/raspi-v153-floor-forward-deadband-lin020/`
- `artifacts/testlogs/2026-05-14-motor-deadband-validation/raspi-v154-floor-forward-deadband-lin024/`
- `artifacts/testlogs/2026-05-14-motor-deadband-validation/raspi-v155-floor-forward-deadband-lin028/`

Depois de varios runs de VO quase parados fisicamente, foi feita uma bateria
motor-only, sem Kinect/RTAB-Map, para calibrar o limiar pratico de movimento no
chao. A bateria 3S media `11.75 V` em repouso, o que nao indicava descarga forte;
o foco foi verificar deadband/atrito/PWM sob carga. Com `v_max=0.50` e
`pwm_max=255`, os comandos testados correspondem aproximadamente aos PWM abaixo.

| Run | Comando | PWM aproximado | Ticks totais | Leitura |
|---|---:|---:|---:|---|
| v151 | `linear_x=-0.12` | `-61` | `L=2`, `R=2` | ainda muito fraco |
| v152 | `linear_x=-0.16` | `-81` | `L=8`, `R=5` | inicio de movimento util |
| v153 | `linear_x=-0.20` | `-102` | `L=8`, `R=10` | movimento mais confiavel |
| v154 | `linear_x=-0.24` | `-122` | `L=10`, `R=10` | bom candidato seguro para VO curta |
| v155 | `linear_x=-0.28` | `-142` | `L=12`, `R=14` | mais forte; usar apenas com caminho livre |

Observacao fisica do operador: as duas ultimas rodadas (`v154` e `v155`) pareceram
boas. Assim, a frente visual continua usando `linear_x < 0`, e o baseline
operacional para proximas baterias curtas de VO/RTAB-Map deve usar
`linear_x=-0.24` para avancos retos curtos, reservando `-0.28` para situacoes com
espaco livre e supervisao. Os ticks continuam sendo evidencia de movimento e
saude relativa; eles **nao** promovem wheel odom para o pipeline de VO.
