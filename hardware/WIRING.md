# Talus-Droid — ligações elétricas

Fonte de verdade das ligações confirmadas da base e da alimentação planejada
para o robô fechado. O diagrama WireViz continua marcado como rascunho enquanto
a ressolda e as medições finais não forem concluídas.

## Arduino Nano

| Pino Nano | Sinal | Destino |
| --- | --- | --- |
| `D4` | `STBY` | driver de motores |
| `D5` | `PWMA` | driver de motores |
| `D6` | `PWMB` | driver de motores |
| `D7` | `AIN1` | driver de motores |
| `D8` | `AIN2` | driver de motores |
| `D9` | `BIN1` | driver de motores |
| `D10` | `BIN2` | driver de motores |
| `D11` | `BUZZER_PIN` | buzzer (+) |
| `D2` | `HALL_L` | encoder esquerdo |
| `D3` | `HALL_R` | encoder direito |
| `A4` | `SDA` | `MPU6050` |
| `A5` | `SCL` | `MPU6050` |
| `5V` | alimentação | `MPU6050` e periféricos compatíveis com 5 V |
| `GND` | referência | driver, buzzer, IMU e encoders |

## Observações

- O buzzer atual está ligado diretamente entre `D11` e `GND`.
- O firmware atual não aplica inversão lógica fixa nos motores. Se uma roda
  girar ao contrário, corrija a fiação do motor na TB6612 ou atualize
  explicitamente as flags `INVERT_*_MOTOR` após um teste suspenso.
- O encoder direito respondeu nos testes iniciais; o esquerdo ainda precisa de
  revisão física.
- O frame da IMU no ROS é `imu_link`.
- O frame-base esperado no ROS é `base_link`.

## Kinect e Raspberry Pi

Os dados do Kinect ficam no lado USB do Raspberry Pi. A alimentação de 12 V não
passa pelo Arduino Nano.

### Testes de bancada

- O adaptador AC próprio do Kinect pode ser usado somente em bancada.
- O adaptador AC e a saída do buck-boost não devem ser conectados
  simultaneamente ao Kinect.

### Robô fechado

O caminho planejado de alimentação é:

```text
pack 3S2P/BMS -> proteção e interruptor do sistema
              -> buck-boost regulado em 12 V
              -> entrada de alimentação do Kinect v1
```

- O Kinect permanece conectado ao Raspberry Pi por USB para dados.
- Antes da ligação final, validar polaridade, tensão de 12 V sob carga e margem
  de corrente do conversor.
- O bringup ROS assume `camera_link` como frame-base da câmera.
- A transformação `base_link -> camera_link` fica configurada no
  `talus_bringup` e deve ser atualizada depois da fixação física definitiva.

O chicote planejado está em `hardware/wireviz/talus-power.yml`.
