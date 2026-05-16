# 🚀 SPACE INVADERS - PREMIUM EDITION

A professional-grade Space Invaders game built with Python and Pygame. Features smooth gameplay, progressive difficulty, health management, and a premium visual experience.

## 🎮 Features

### Gameplay
- **Classic 2D Top-Down Action**: Defend against waves of alien invaders
- **Progressive Difficulty**: Each wave increases in intensity with more enemies and faster movement
- **Health System**: Player health bar with visual feedback (green=healthy, orange=damaged)
- **Scoring System**: Earn points by destroying aliens (100 pts) and eliminating them with collisions (50 pts)
- **Wave System**: Complete waves to progress, with increasing challenges

### Premium Features
- **Smooth Animations**: 
  - Pulsing alien animation for visual polish
  - Expanding explosion effects when enemies are destroyed
  - Glowing bullets with colored trails (cyan for player, red for enemies)
- **Professional UI**:
  - Real-time HUD showing score, health bar, current wave, and lives
  - Animated menu with clear instructions
  - Wave completion screen with auto-progression
  - Game over screen with final statistics
- **Starfield Background**: Subtle moving background effect
- **Sound-Ready Architecture**: Framework ready for sound effects (can be easily added)

### Controls
| Key | Action |
|-----|--------|
| **Arrow Keys** | Move player spaceship |
| **SPACE** | Shoot bullets / Start game / Restart |
| **P** | Pause/Resume game |

## 📋 Requirements

- Python 3.7+
- Pygame 2.0+
- Your custom `shooter.png` and `alien.png` image files

## 🚀 Installation & Setup

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Prepare Assets
Make sure you have the following images in the game directory:
- `shooter.png` - Your player spaceship image (will be scaled to 60x60px)
- `alien.png` - Enemy alien image (will be scaled to 50x50px)

**Note**: For best results, use PNG images with transparency (alpha channel). The game will automatically scale your images to fit.

### 3. Run the Game
```bash
python space_invaders.py
```

## 🎯 Game Progression

### Difficulty Scaling
Each new wave:
- Adds 2 more enemies (starting with 5 in wave 1)
- Increases enemy speed by 30%
- Increases enemy fire rate slightly
- Challenges increase with each progression

### Scoring Breakdown
- **Enemy Destroyed by Bullet**: 100 points
- **Enemy Destroyed by Collision**: 50 points
- **Perfect Wave (no lives lost)**: Bonus multiplier on next wave

## 🎨 Visual Customization

### Color Scheme
The game uses a premium dark theme with cyan accents:
- **Background**: Deep blue-purple (`#0F0F23`)
- **Accent**: Bright cyan (`#00FFC8`)
- **Health (Good)**: Green
- **Health (Low)**: Orange
- **Damage**: Red

### Modifying Colors
Edit these constants in `space_invaders.py`:
```python
BG_COLOR = (15, 15, 35)      # Background color
ACCENT_COLOR = (0, 255, 200)  # UI accent color
```

## 📊 Code Architecture

### Core Classes
- **SpaceInvadersGame**: Main game controller and event loop
- **Player**: Player spaceship with health, movement, and fire mechanics
- **Alien**: Enemy sprites with wave motion and random fire
- **Bullet**: Projectile system for collisions
- **Explosion**: Particle effect animations
- **HUD**: On-screen display rendering

All classes use object-oriented design for easy modification and extension.

## 🛠️ Future Enhancements

Ready to add:
- Sound effects (shoot, explosion, wave complete)
- Power-ups (extra health, rapid fire, shield)
- Boss battles at wave milestones
- Leaderboards and high scores
- Different weapon types
- Enemy variations with unique behaviors

## ⚙️ Tips for Premium Feel

1. **Smooth Movement**: Adjust `Player.speed` (7) for responsive controls
2. **Difficulty Balance**: Modify `Alien.fire_chance` (0.005) for challenge
3. **Visual Polish**: The pulsing alien and explosion effects give premium feel
4. **Screen Size**: Default 1200x800px - modify `SCREEN_WIDTH` and `SCREEN_HEIGHT` for different resolutions

## 📝 License

Free to use and modify for personal projects.

---

**Enjoy defending Earth from the alien invasion! 🛸👽**
