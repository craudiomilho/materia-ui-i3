# Materia-UI para i3wm

Versão para **i3wm** do tema **Materia-UI** — a interface de janelas do *Final Fantasy VII* (1997): azul-marinho profundo, bisel prateado, rótulos ciano, seleção em azul HP, detalhes em amarelo/vermelho/verde e a fonte pixelada **Reactor7**.

![Prévia do Materia-UI para i3wm](docs/preview.png)

> Imagem ilustrativa gerada a partir da paleta, fontes e blocos reais do tema.

## O que está incluído

| Peça | Arquivo / destino | Descrição |
|---|---|---|
| Tema do i3 | `theme/materia-ui.conf` → `~/.config/i3/materia-ui/materia-ui.conf` | Fonte Reactor7, bordas/título em azul FF7, gaps, cores `client.*` e bloco `bar` |
| Barra i3bar | `theme/status/materia-status.py` | `status_command` próprio em Python (sem dependências): workspaces em tiles com bisel, indicador de modo e módulos CPU, MEM, HD, VOL, REDE, BAT, HORA e DATA |
| Rofi | `theme/rofi/materia-ui.rasi` → `~/.local/share/rofi/themes/` | Janela FF7 com borda prateada, campo de busca em bisel e seleção azul HP |
| dmenu | `theme/dmenu-materia.sh` | Wrapper do `dmenu_run` com cores/fonte do tema |
| Xresources | `theme/Xresources` | Paleta FF7 para xterm/urxvt e apps X11 (`xrdb -merge`) |
| Bloqueio | `theme/lock-materia.sh` + `assets/lock.png` | `i3lock` com papel de parede escurecido do tema |
| Papel de parede | `assets/wallpaper.png` | O mesmo 4K "Materia Orbs" do tema Plasma |
| Fontes | `assets/fonts/` → `~/.local/share/fonts/Materia-UI/` | Reactor7 e Silkscreen |

## Instalação

Requisitos: `i3` (testado em 4.25.1 com `gaps` embutido), `i3bar`, `feh`, `rofi`, `dmenu`, `xrdb`, `i3lock` e `python3`. `pactl` é opcional (módulo VOL); sem ele o módulo é omitido.

```bash
git clone https://github.com/craudiomilho/materia-ui-i3.git ~/Projetos/materia-ui-i3
cd ~/Projetos/materia-ui-i3

./install.sh    # só copia os arquivos do tema (não mexe no config do i3)
./apply.sh      # instala, faz backup do ~/.config/i3/config, aplica o tema e recarrega o i3
# ou, para voltar ao config anterior:
./restore.sh
```

O `apply.sh`:

1. guarda uma cópia do `~/.config/i3/config` em `backup-i3/config-<data>` (link `latest`);
2. remove o bloco `bar { ... }`, `font`, `client.*`, `gaps`, `smart_gaps`, `default_border` e `title_align` antigos e insere o bloco do tema (`# >>> materia-ui theme >>>` … `# <<< materia-ui theme <<<`);
3. troca o comando de lock (`set $Locker ...`) por `lock-materia.sh`, o wallpaper do `feh` pelo do tema e adiciona `xrdb -merge`;
4. passa a usar `dmenu-materia` no atalho de `dmenu_run` e adiciona `-theme materia-ui` ao `rofi -show drun`;
5. **preserva todos os outros atalhos, modos e scripts** do seu config;
6. valida o resultado com `i3 -C` antes de gravar e, se o i3 estiver rodando, executa `i3-msg restart`.

O patch é idempotente: rodar `apply.sh` de novo não duplica blocos.

> Para editar o tema depois, altere os arquivos em `theme/` neste projeto e rode `./apply.sh` novamente (ou edite direto `~/.config/i3/materia-ui/` se não for reaplicar).

## Barra (`materia-status`)

A barra é gerada em JSON (protocolo i3bar v1). Cada workspace vira um “tile” com bisel de 1 px simulado pelas cores de borda do i3bar:

| Estado | Fundo | Texto | Borda |
|---|---|---|---|
| Focado | `#2444dc` (azul HP) | `#ffffff` | `#eceef2` / `#16309c` |
| Visível | `#10267a` | `#f0f0f4` | `#989aa8` / `#181a48` |
| Inativo | `#050a2c` | `#8a8eb8` | `#44466c` / `#181a48` |
| Urgente | `#521420` | `#f0e442` | `#f0e442` / `#e83838` |

Os módulos de status são pares “rótulo ciano + valor claro” dentro de um mesmo tile (`#050b3c` com borda prateada). Módulos disponíveis: `cpu`, `mem`, `disk`, `vol`, `net`, `bat`, `clock`. Para escolher quais aparecem (e a ordem), edite o `status_command` do bloco `bar`:

```
status_command env MATERIA_MODULES=cpu,mem,disk,vol,net,bat,clock ~/.config/i3/materia-ui/status/materia-status.py
```

Cores e limiares (amarelo/vermelho) ficam no topo de `theme/status/materia-status.py`.

## Rofi, dmenu, Xresources e lock

- **Rofi**: `rofi -show drun -theme materia-ui` (ou `rofi -show run -theme materia-ui`). O tema fica em `~/.local/share/rofi/themes/materia-ui.rasi`; edite lá ou em `theme/rofi/materia-ui.rasi`.
- **dmenu**: `~/.config/i3/materia-ui/dmenu-materia` (fonte `Reactor7:size=13`; pode sobrescrever com `MATERIA_DMENU_FONT`).
- **Xresources**: carregado no início da sessão pelo `exec_always xrdb -merge ~/.config/i3/materia-ui/Xresources`; define paleta FF7 e `XTerm*faceName: Reactor7`.
- **Lock**: `~/.config/i3/materia-ui/lock-materia.sh` executa `i3lock -i lock.png -c 000030` (imagem = wallpaper escurecido com vinheta).

## Limitações do i3

O i3 não desenha molduras com gradiente/bisel arredondado como o KWin/Aurorae do tema Plasma: as janelas usam **borda sólida de 2 px + barra de título** (`client.*`), com fonte Reactor7. A “cara” FF7 vem da combinação dessas cores com a barra em tiles, o rofi/dmenu e o papel de parede. O `client.focused` usa borda ciano `#7cf4ff` e título azul `#0b1c94`; se preferir borda prateada, troque por `#eceef2`.

## Estrutura do projeto

```
materia-ui-i3/
├── install.sh / apply.sh / restore.sh
├── theme/
│   ├── materia-ui.conf          # bloco de tema para o i3
│   ├── Xresources
│   ├── status/materia-status.py # status_command do i3bar
│   ├── rofi/materia-ui.rasi
│   ├── dmenu-materia.sh
│   └── lock-materia.sh
├── tools/
│   ├── patch_i3_config.py       # integra o tema ao config existente (com backup)
│   └── make_preview.py          # gera docs/preview.png
├── assets/
│   ├── wallpaper.png            # 3840×2160
│   ├── lock.png                 # fundo do i3lock
│   └── fonts/                   # Reactor7 + licenças
└── docs/preview.png
```

## Créditos e licenças

- Continuação do tema [Materia-UI para Plasma 6](https://github.com/craudiomilho/materia-ui-plasma6), inspirado em [materia-ui](https://github.com/bruceblay/materia-ui) (MIT).
- Fonte **Reactor7**, de Caveras (FontStruct): CC BY-NC-SA 3.0 (`assets/fonts/Reactor7-LICENSE.txt`).
- Fonte **Silkscreen**: SIL Open Font License (`assets/fonts/OFL.txt`).
- Código e arquivos deste tema: MIT (`LICENSE`).
- *Final Fantasy VII* é marca da Square Enix Holdings Co., Ltd. Projeto de fã, não oficial e sem fins comerciais.
