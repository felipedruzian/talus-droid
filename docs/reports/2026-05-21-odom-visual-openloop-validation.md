# Odometria visual e open-loop — 2026-05-21

## Escopo

Bateria curta no chao para responder se ainda havia uma saida barata e pratica
para melhorar odometria/movimento do Talus-Droid sem trocar o RTAB-Map e sem
promover os Hall/encoders para wheel odom oficial. Os motores foram usados como
atuadores open-loop via `/cmd_vel`; os ticks Hall entraram apenas como evidencia
auxiliar de movimento.

Termos: **VO** e odometria visual por camera; **yaw** e a rotacao do robo no
plano do chao; **TF** e a arvore de transformacoes do ROS entre `map`, `odom`,
`base_link`, camera e IMU.

Artefatos sincronizados:

```text
artifacts/testlogs/2026-05-21-odom-visual-openloop-validation/
```

Runs principais: `v161`, `v166` a `v175`.

## Preflight

Antes dos testes, o `raspi` estava ligado havia aproximadamente 15 dias, mas
sem sinais de sobrecarga: disco com 14% de uso, temperatura em torno de 45 °C,
`throttled=0x0`, Kinect e `/dev/ttyUSB0` visiveis e sem stack ROS ativa.

O primeiro run planejado, `v161`, falhou antes de qualquer motor:

```text
kinect_ros2_node: Failed to open Kinect device
missing_topics=/image_raw,/depth/image_raw,/camera_info
```

Um teste minimo logo depois abriu o Kinect normalmente. Portanto `v161` deve ser
tratado como falha transitoria de primeira abertura do Kinect/libfreenect depois
de longo idle. Para baterias futuras, fazer prewarm/retry do Kinect antes de
contar o primeiro run como evidencia.

## Resultados

| Run | Objetivo | Evidencia | Leitura |
|---|---|---|---|
| v166 | parado, drift da VO | `quality_median=278`, `registration_failed=0`, DB `Node=35`, `Feature=30929`, ticks `0/0`, `odom_delta_xyz=(0.00002,0.00064,0)`, `map_base_yaw_delta=-0.031°` | melhor evidencia de que Kinect/RTAB-Map nao deriva parado depois da inicializacao |
| v167 | avanco `linear.x=-0.24` por 2 s | `quality_median=248`, `registration_failed=0`, DB `Node=33`, ticks `8/9`, segmento `dx=0.095 m`, `dy=-0.020 m`, yaw `-2.88°` | VO em movimento curto funcionou de forma util |
| v168 | repeticao do avanco `-0.24` | `quality_median=220`, `registration_failed=1`, DB `Node=22`, ticks `9/11`, segmento `dx=0.067 m`, yaw `-3.55°` | repetiu movimento, mas com qualidade menor |
| v169 | retidao open-loop com RTAB-Map | `quality_median=153`, `registration_failed=2`, DB `Node=12`, ticks `9/12` | util para movimento fisico; fraco para VO |
| v170 | giro `angular.z=0.30` | ticks `0/0` | abaixo do deadband de giro |
| v171 | avanco `-0.24` com warmup maior | `quality_median=113`, `registration_failed=2`, DB `Node=7`, ticks `8/13` | VO intermitente/atrasada; nao usar como melhor evidencia |
| v172 | motor-only retidao `-0.24` por 2.5 s | segmento ticks `L=13`, `R=14`; total `L=13`, `R=16` | melhor evidencia desta rodada para avanco open-loop curto e quase simetrico |
| v173 | giro `angular.z=1.80` por 0.7 s | ticks `0/0` | ainda abaixo do limiar pratico de giro parado |
| v174 | motor-only giro `angular.z=2.40` por 0.7 s | segmento ticks `L=2`, `R=2`; total `L=4`, `R=2` | inicio de giro real, mas ainda fraco/curto |
| v175 | motor-only giro `angular.z=3.00` por 0.7 s | segmento ticks `L=3`, `R=4`; total `L=4`, `R=4` | melhor baseline atual para pulso curto de giro parado |

Os ticks Hall confirmam movimento bruto, mas nao devem ser lidos como odometria
oficial nem como direcao assinada suficiente para navegação.

## Interpretacao

O Kinect/RTAB-Map nao e ruim a ponto de inviabilizar odometria RGB-D. A v166
mostra que, com o robo parado, a translacao ficou praticamente nula e
`map -> base_link` permaneceu estavel. O salto grande de yaw visto em alguns
resumos vem da inicializacao do heading pela IMU sem magnetometro; a leitura de
drift deve ignorar esse salto inicial e medir depois da primeira amostra real.

Em movimento curto, a VO funciona mas e intermitente. v167/v168 geraram DBs
uteis e deslocamento estimado; v171 mostrou atualizacao tardia e qualidade baixa.
Assim, RTAB-Map segue como baseline de micro-mapeamento controlado, mas ainda nao
como odometria robusta para navegacao autonoma pela casa.

A base mecanica respondeu melhor em motor-only: `linear.x=-0.24` por 2.5 s gerou
ticks quase simetricos no segmento principal. Para giro parado, `angular.z=0.30`
e `1.80` nao bastaram; `2.40` iniciou movimento; `3.00` por 0.7 s foi o melhor
pulso curto desta rodada.

## Baselines praticos

```text
avanco curto:
  linear.x=-0.24
  duracao: 2.0 a 2.5 s
  evidencia esperada: ~8-14 ticks por roda

giro parado curto:
  angular.z=3.0
  duracao: ~0.7 s
  evidencia esperada: ~3-4 ticks por roda
```

Manter wheel odom fora do pipeline de VO/RTAB-Map ate manutencao dos Hall/imas.
Usar ticks apenas para diagnostico de movimento e simetria. Para avaliar
RTAB-Map, preferir cena texturizada, luz ligada, topicos raw locais,
`approx_sync_max_interval:=0.025`, `wait_imu_to_init:=true` e prewarm do Kinect.

## Conclusao para o TCC

Ainda nao ha odometria robusta para navegacao autonoma. Ha, porem, uma base
experimental defendivel: comandos open-loop curtos calibraveis, RTAB-Map estavel
parado, VO RGB-D util em alguns avancos curtos e limites claros quando a
qualidade visual/taxa cai. A otimizacao pratica deve ser descrita como ajuste de
pipeline e protocolo experimental em hardware restrito, nao como troca de
algoritmo SLAM.

Conclusao curta: o Talus-Droid ainda nao tem odometria robusta, mas ja tem
microdeslocamentos calibraveis e uma odometria visual RGB-D que funciona sob
condicoes controladas.
