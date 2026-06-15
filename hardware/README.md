# Talus-Droid hardware diagrams

Rascunhos textuais para gerar/visualizar ligacoes do Talus-Droid sem desenhar tudo do zero.

## Wokwi — topo/protoboard/sinais

Arquivos:

- `wokwi/diagram.json`: desenho visual inicial com Arduino Nano, MPU-6050, Halls, TB6612, bucks e conectores de alimentacao.
- `wokwi/*.chip.json`: placeholders de pinout para pecas que o Wokwi nao tem nativamente ou que aqui servem so como bloco visual.

Uso recomendado:

1. Abrir/criar projeto em <https://wokwi.com/>.
2. Substituir o `diagram.json` do projeto pelo conteudo de `hardware/wokwi/diagram.json`.
3. Enviar tambem os arquivos `*.chip.json` se o editor pedir as definicoes dos custom chips.
4. Usar o editor visual para arrastar/reorganizar as pecas e fios.

Este rascunho e para visualizar ligacoes, nao para simular fielmente TB6612/DRV8833/bucks/Kinect.

## WireViz — chicote interno/energia

Arquivo:

- `wireviz/talus-power.yml`: fonte YAML do diagrama de chicote: packs, P1, fusivel, interruptores, bucks e saidas para o topo.

Gerar localmente, se `wireviz` estiver instalado:

```bash
wireviz hardware/wireviz/talus-power.yml
```

Saidas esperadas no mesmo diretorio:

- `talus-power.svg`
- `talus-power.png`
- `talus-power.html`
- `talus-power.bom.tsv`

Se nao estiver instalado:

```bash
python3 -m pip install --user wireviz
```

O WireViz e melhor para chicotes/conectores; o Wokwi e melhor para reorganizar visualmente placas e fios de sinais.
