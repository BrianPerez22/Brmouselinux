# Brmouselinux

Colección de **8 cursores cromáticos** para Linux con **soporte nativo para Hyprcursor (vectorial SVG)** y **Xcursor (GTK, Qt, Electron y X11)**.

Combina la silueta redondeada y las **animaciones suaves de 54 fotogramas** de [`Bibata-Modern-Ice`](https://github.com/ful1e5/Bibata_Cursor) con la onda curva estilo [`ArcStarry-Cursors`](https://github.com/yeyushengfan258/ArcStarry-Cursors) a lo largo de toda la escala cromática.

![Vista previa de las 8 variantes de Brmouselinux](preview.png)

---

## Variantes incluidas (8 colores)

| ID de tema | Argumento CLI | Color de onda | Paleta del spinner animado |
| --- | --- | --- | --- |
| `Brmouselinux-Red` | `red` | `#E63950` (Carmesí) | `#FF9E7D` · `#FF6B6B` · `#E63950` · `#C81E3A` |
| `Brmouselinux-Orange` | `orange` | `#F97316` (Naranja) | `#FDBA74` · `#FB923C` · `#F97316` · `#C2410C` |
| `Brmouselinux-Yellow` | `yellow` | `#EAB308` (Amarillo) | `#FEF08A` · `#FACC15` · `#EAB308` · `#CA8A04` |
| `Brmouselinux-Green` | `green` | `#10B981` (Esmeralda) | `#A3E635` · `#34D399` · `#10B981` · `#047857` |
| `Brmouselinux-Cyan` | `cyan` | `#00A8D6` (Aguamarina) | `#00E5FF` · `#38BDF8` · `#7C3AED` · `#00A0C8` |
| `Brmouselinux-Blue` | `blue` | `#2563EB` (Cobalto) | `#93C5FD` · `#60A5FA` · `#2563EB` · `#1D4ED8` |
| `Brmouselinux-Purple` | `purple` | `#9333EA` (Violeta) | `#E9D5FF` · `#C084FC` · `#9333EA` · `#6B21A8` |
| `Brmouselinux-Pink` | `pink` | `#EC4899` (Magenta) | `#FBCFE8` · `#F472B6` · `#EC4899` · `#BE185D` |

---

## Requisitos

El repositorio es ultraligero (~2 MB) porque guarda una sola base comprimida y genera las variantes que elijas en segundos. Necesitas:

- `python3`
- `rsvg-convert` (`librsvg`)
- `ffmpeg`
- `tar` y `xz`

### Instalar dependencias por distribución

**Arch Linux / CachyOS / Manjaro:**
```bash
sudo pacman -S --needed python librsvg ffmpeg tar xz
```

**Ubuntu / Debian / Linux Mint:**
```bash
sudo apt update && sudo apt install -y python3 librsvg2-bin ffmpeg tar xz-utils
```

**Fedora:**
```bash
sudo dnf install -y python3 librsvg2-tools ffmpeg tar xz
```

---

## Instalación

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/BrianPerez22/Brmouselinux.git
   cd Brmouselinux
   ```

2. **Ejecuta el instalador:**

   - **Instalar las 8 variantes** (solo para tu usuario, en `~/.local/share/icons`):
     ```bash
     ./install.sh
     ```

   - **Instalar solo las variantes que quieras:**
     ```bash
     ./install.sh red cyan purple
     ```

   - **Instalar para todo el sistema** (`/usr/share/icons`):
     ```bash
     sudo ./install.sh --global
     ```

*(En Fish shell los mismos comandos funcionan igual sin cambios.)*

---

## Cómo activar el cursor

Reemplaza `Brmouselinux-Cyan` por la variante que quieras (`Brmouselinux-Red`, `Brmouselinux-Orange`, `Brmouselinux-Yellow`, `Brmouselinux-Green`, `Brmouselinux-Cyan`, `Brmouselinux-Blue`, `Brmouselinux-Purple`, `Brmouselinux-Pink`).

### 1. Hyprland

**Aplicar al instante:**
```bash
hyprctl setcursor Brmouselinux-Cyan 24
```

**Dejarlo permanente:**

- Con **UWSM** (`~/.config/uwsm/env`):
  ```bash
  export HYPRCURSOR_THEME="Brmouselinux-Cyan"
  export HYPRCURSOR_SIZE=24
  export XCURSOR_THEME="Brmouselinux-Cyan"
  export XCURSOR_SIZE=24
  ```
- Con **`hyprland.conf`** clásico:
  ```ini
  env = HYPRCURSOR_THEME,Brmouselinux-Cyan
  env = HYPRCURSOR_SIZE,24
  env = XCURSOR_THEME,Brmouselinux-Cyan
  env = XCURSOR_SIZE,24
  ```
- Con **Hyprland Lua** (`~/.config/hypr/config/environment.lua`):
  ```lua
  hl.env("HYPRCURSOR_THEME", "Brmouselinux-Cyan")
  hl.env("HYPRCURSOR_SIZE", "24")
  hl.env("XCURSOR_THEME", "Brmouselinux-Cyan")
  hl.env("XCURSOR_SIZE", "24")
  ```

### 2. GNOME / GTK3 / GTK4 / Nautilus

```bash
gsettings set org.gnome.desktop.interface cursor-theme 'Brmouselinux-Cyan'
gsettings set org.gnome.desktop.interface cursor-size 24
```

Y en `~/.config/gtk-3.0/settings.ini`:
```ini
[Settings]
gtk-cursor-theme-name=Brmouselinux-Cyan
gtk-cursor-theme-size=24
```

### 3. KDE Plasma

Ve a **Preferencias del sistema → Apariencia → Cursores** y elige **Brmouselinux Cyan** (o la variante que prefieras).

### 4. XFCE

Ve a **Configuración → Ratón y panel táctil → Tema** y elige tu variante de **Brmouselinux**.

### 5. Fallback universal (`~/.icons/default/index.theme`)

Para aplicaciones X11, Electron o Flatpak que no respetan `gsettings`:
```ini
[Icon Theme]
Name=Default
Comment=Default Cursor Theme
Inherits=Brmouselinux-Cyan
```

*(Si alguna aplicación ya estaba abierta, ciérrala y vuélvela a abrir para ver el nuevo cursor.)*

---

## Desinstalación

**Solo tu usuario:**
```bash
./uninstall.sh
```

**Global (todo el sistema):**
```bash
sudo ./uninstall.sh --global
```

---

## Créditos y licencia

- Base de formas, animaciones y arquitectura Hyprcursor/Xcursor: **[Bibata Cursor (`Bibata-Modern-Ice`)](https://github.com/ful1e5/Bibata_Cursor)** por Abdulkaiz Khatri (`ful1e5`).
- Inspiración de la onda curva de color en el puntero: **[ArcStarry-Cursors](https://github.com/yeyushengfan258/ArcStarry-Cursors)** por `yeyushengfan258`.
- Distribuido bajo licencia **[GPL-3.0](LICENSE)**.
