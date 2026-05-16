# 🚀 SETUP GUIDE - Space Invaders Premium Edition

Complete guide for setting up and running your Space Invaders game on Windows and the web.

## 📋 Quick Start (Desktop)

### Option 1: Direct Run (Easiest)

1. **Open PowerShell** in the game folder:
   - Navigate to `C:\Users\revan\Music\rl_game`
   - Right-click → "Open with PowerShell"

2. **Install dependencies**:
   ```powershell
   pip install pygame
   ```

3. **Run the game**:
   ```powershell
   python space_invaders.py
   ```

That's it! The game should launch in fullcolor glory.

---

## 🐍 Detailed Installation (Windows)

### Step 1: Verify Python Installation
```powershell
python --version
```
Should show Python 3.7 or higher. If not, install from [python.org](https://python.org)

### Step 2: Install Pygame
```powershell
pip install pygame
```

Or from the requirements file:
```powershell
pip install -r requirements.txt
```

### Step 3: Verify Assets
Make sure these files are in your game directory:
- ✅ `shooter.png` (your player ship)
- ✅ `alien.png` (enemy sprite)
- ✅ `space_invaders.py` (main game)

### Step 4: Run!
```powershell
python space_invaders.py
```

---

## 🌐 Web Deployment (Browser Version)

### Prerequisites
```powershell
pip install pygbag
```

### Build for Web
```powershell
pygbag space_invaders_web.py
```

**Note**: Web version generates fallback shapes instead of loading PNG files, so it works in any browser!

### Run Web Version
After building, follow the output instructions. Typically:
```
Open http://localhost:8000/
```

---

## 🎮 How to Play

| Action | Control |
|--------|---------|
| **Move Ship** | ← → ↑ ↓ (Arrow Keys) |
| **Shoot** | SPACE |
| **Pause** | P |
| **Start Game** | SPACE (from menu) |
| **Restart** | SPACE (game over screen) |

## 🎯 Game Objectives

1. Destroy alien waves without losing all 3 lives
2. Each destroyed alien = 100 points
3. Complete waves to progress through increasing difficulty
4. Watch your health! If it reaches 0, it's game over
5. Try to reach the highest wave possible

---

## ⚙️ Troubleshooting

### "pygame not found" error
```powershell
pip install --upgrade pygame
```

### "Image file not found" warning
- Make sure `shooter.png` and `alien.png` are in the same folder as `space_invaders.py`
- The game will still run with placeholder shapes if images are missing

### Game runs slowly
- Close other programs
- Try lowering resolution in the code:
  - Open `space_invaders.py`
  - Change `SCREEN_WIDTH = 800` and `SCREEN_HEIGHT = 600`
  - Adjust `FPS = 30` to 45 if needed

### Can't move or shoot
- Make sure the game window is **focused** (click on it)
- Try different key combinations
- Check if CAPS LOCK is on (it shouldn't affect arrow keys though)

---

## 🎨 Customization

### Change Game Colors
Edit `space_invaders.py`, find these lines:
```python
BG_COLOR = (15, 15, 35)      # Dark purple background
ACCENT_COLOR = (0, 255, 200)  # Cyan highlights
```

Change the RGB values (0-255) to your preference:
- Red: `(255, 0, 0)`
- Green: `(0, 255, 0)`
- Blue: `(0, 0, 255)`
- Purple: `(128, 0, 128)`

### Adjust Difficulty
In `space_invaders.py`, modify these values:

```python
# Player speed (higher = faster)
self.speed = 7

# Player fire rate (lower = faster shooting)
self.fire_rate = 8

# Alien fire probability (higher = more bullets)
self.fire_chance = 0.005

# Alien speed multiplier progression (higher = gets harder faster)
self.config.enemy_speed_multiplier += 0.3
```

### Adjust Window Size
```python
SCREEN_WIDTH = 1200   # Change to 1024, 1366, etc.
SCREEN_HEIGHT = 800   # Change to 768, 1024, etc.
```

---

## 📦 Project Files

```
rl_game/
├── space_invaders.py          # Main desktop game (USE THIS)
├── space_invaders_web.py      # Web version (for browsers)
├── shooter.png                # Your player image
├── alien.png                  # Your enemy image
├── requirements.txt           # Python dependencies
├── README.md                  # Game features & documentation
├── SETUP.md                   # This file
└── build/                     # Created by pygbag (ignore)
```

---

## 🚀 Advanced: Running on Different Ports

If port 8000 is already in use:
```powershell
pygbag --port 8001 space_invaders_web.py
```

Then visit `http://localhost:8001`

---

## 🖼️ Asset Optimization Tips

For best results:
1. **Image Format**: Use PNG with transparency (alpha channel)
2. **Image Size**: Keep around 100x100px (game will scale automatically)
3. **Color**: Use bright colors that contrast with the dark background
4. **Texture**: Simple, clean shapes work best for fast-paced gameplay

---

## 💡 Performance Tips

- Keep window focused for smooth input response
- Close background programs for better FPS
- The game targets 60 FPS but works fine at 30 FPS if needed
- Disabling star background can slightly boost performance

To disable stars, comment out these lines in `draw()`:
```python
# for star in self.stars:
#     pygame.draw.circle(self.screen, (200, 200, 200), (star[0], star[1]), star[2])
```

---

## 🐛 Report Issues

If you encounter bugs:
1. Note the exact error message
2. Check if assets are in the correct location
3. Try reinstalling pygame: `pip uninstall pygame && pip install pygame`
4. Ensure no other game/fullscreen app is running

---

## ✨ Next Steps

Consider adding:
- Sound effects (use `pygame.mixer`)
- Power-ups
- Boss enemies
- Leaderboard
- Particle effects (already has explosion animation!)
- Different weapon types

All the code is well-commented and uses OOP, so modifications are straightforward!

---

**Enjoy destroying aliens! 🎮✨**
