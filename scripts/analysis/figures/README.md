# Figure generation workflow

Scripts versionados para gerar figuras tecnicas do Talus-Droid a partir dos
artefatos de teste. O objetivo e evitar figuras feitas apenas por snippets
temporarios ou ajustes manuais nao rastreaveis.

Regra de hosts:

```text
raspi coleta -> talus organiza/versiona -> aiquitude visualiza/gera -> tcc-monografia publica
```

## Scripts

- `figure_style_unipampa.py`: perfil Matplotlib ajustavel para figuras da
  monografia seguindo o padrao pratico UNIPAMPA/ABNT: sem titulo interno, fonte
  legivel, grade discreta, legenda fora dos dados quando necessario, exportacao
  em PNG/PDF/SVG e fonte/caption fora da imagem.
- `generate_vo_floor_figures.py`: gera figuras da frente VO/RTAB-Map/open-loop
  a partir de TUM/CSV ja extraidos para `artifacts/figures/<data-frente>/`.
  A chave `motor_deadband_overview` combina as baterias v151-v155 e v170-v175
  em dois paineis, mas elas continuam sendo testes distintos: v151-v155 varre
  `linear.x` para avanço; v170-v175 varre `angular.z` para giro parado. O
  componente nao varrido e apenas contexto de comando zero/ausente, nao metrica
  de resposta inferida.
- `presets/*.json`: seleciona entradas, rotulos, estilo e nomes de saida de uma
  bateria especifica.

## Exemplo seguro para teste

```bash
cd /home/felip/repos/talus-droid
python3 scripts/analysis/figures/generate_vo_floor_figures.py \
  --preset scripts/analysis/figures/presets/2026-05-21-odom-visual-openloop.json \
  --figures pipeline \
  --output-dir /tmp/opencode/talus-figures-test
```

Esse exemplo gera apenas a figura `pipeline`, que nao depende dos CSV/TUM em
`artifacts/figures/<data-frente>/` e serve como smoke test do ambiente
Matplotlib/script.

## Geracao tecnica no pacote de artefatos

```bash
cd /home/felip/repos/talus-droid
python3 scripts/analysis/figures/generate_vo_floor_figures.py \
  --preset scripts/analysis/figures/presets/2026-05-21-odom-visual-openloop.json \
  --output-dir artifacts/figures/2026-05-21-odom-visual-openloop
```

## Publicacao explicita para a monografia

Use somente depois de revisar as figuras geradas:

```bash
cd /home/felip/repos/talus-droid
python3 scripts/analysis/figures/generate_vo_floor_figures.py \
  --preset scripts/analysis/figures/presets/2026-05-21-odom-visual-openloop.json \
  --output-dir artifacts/figures/2026-05-21-odom-visual-openloop \
  --export-monografia /home/felip/repos/tcc-monografia/figuras \
  --overwrite
```

O LaTeX da monografia deve referenciar apenas arquivos em
`tcc-monografia/figuras/`, nunca caminhos diretos de `talus-droid`.

## Publicacao para comparacao visual no aiquitude

Para comparar iteracoes sem substituir as figuras antigas no `aiquitude`, use o
publisher com colisao estilo Windows. Ele usa SSH para consultar nomes existentes
no destino e SCP para copiar arquivo a arquivo com o proximo sufixo livre:

```text
figura.png -> figura_(1).png -> figura_(2).png
```

Dry-run, sem copiar, mas ainda consultando o destino por SSH para escolher nomes
sem colisao:

```bash
cd /home/felip/repos/talus-droid
python3 scripts/analysis/figures/publish_figures_to_aiquitude.py \
  --source-dir artifacts/figures/2026-05-21-odom-visual-openloop \
  --remote-host aiquitude \
  --remote-dir /home/felip/repos/talus-droid/artifacts/figures/2026-05-21-odom-visual-openloop \
  --formats png pdf svg
```

Copiar de fato:

```bash
cd /home/felip/repos/talus-droid
python3 scripts/analysis/figures/publish_figures_to_aiquitude.py \
  --source-dir artifacts/figures/2026-05-21-odom-visual-openloop \
  --remote-host aiquitude \
  --remote-dir /home/felip/repos/talus-droid/artifacts/figures/2026-05-21-odom-visual-openloop \
  --formats png pdf svg \
  --apply
```

Nao usar `rsync` para esse caso: `rsync` e apropriado para espelhar diretorios,
mas aqui queremos preservar cada versao visual para comparacao lado a lado.
