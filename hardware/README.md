# Diagramas de hardware do Talus-Droid

Rascunhos textuais para gerar e visualizar as ligações do Talus-Droid sem
desenhar tudo do zero. As ligações confirmadas e as diferenças entre bancada e
montagem final ficam em `WIRING.md`.

## Wokwi — topo/protoboard/sinais

Arquivos:

- `wokwi/diagram.json`: desenho visual inicial com Arduino Nano, MPU-6050,
  sensores Hall, TB6612, bucks e conectores de alimentação.
- `wokwi/*.chip.json`: placeholders de pinout para peças que o Wokwi não tem
  nativamente ou que servem apenas como bloco visual.

Uso recomendado:

1. Abrir/criar projeto em <https://wokwi.com/>.
2. Substituir o `diagram.json` do projeto pelo conteúdo de `hardware/wokwi/diagram.json`.
3. Enviar também os arquivos `*.chip.json` se o editor pedir as definições dos chips personalizados.
4. Usar o editor visual para arrastar e reorganizar as peças e os fios.

Este rascunho serve para visualizar ligações, não para simular fielmente
TB6612, DRV8833, bucks ou Kinect.

## WireViz — chicote interno/energia

Arquivo:

- `wireviz/talus-power.yml`: fonte YAML do diagrama planejado do chicote: packs,
  P1, fusível, interruptores, bucks, buck-boost de 12 V do Kinect e saídas para
  o topo.

O adaptador AC do Kinect é permitido somente em testes de bancada. No robô
fechado, o diagrama prevê alimentação pelo pack do sistema e por um conversor
buck-boost regulado em 12 V.

Gerar localmente, se `wireviz` estiver instalado:

```bash
wireviz hardware/wireviz/talus-power.yml
```

Saídas esperadas no mesmo diretório:

- `talus-power.svg`
- `talus-power.png`
- `talus-power.html`
- `talus-power.bom.tsv`

Se não estiver instalado:

```bash
python3 -m pip install --user wireviz
```

O WireViz é melhor para chicotes e conectores; o Wokwi é melhor para reorganizar
visualmente placas e fios de sinais.
