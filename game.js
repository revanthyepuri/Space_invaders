/**
 * SPACE INVADERS — Premium Edition
 * Built with HTML5 Canvas & Vanilla JavaScript
 * Features: Progressive waves, particle explosions, glow effects,
 *           health system, starfield parallax, and smooth 60fps gameplay.
 */

// ========================
// CANVAS SETUP
// ========================
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const W = 1000;
const H = 700;
canvas.width = W;
canvas.height = H;

// ========================
// UI ELEMENTS
// ========================
const ui = {
    hud:            document.getElementById('hud'),
    menuScreen:     document.getElementById('menu-screen'),
    pauseScreen:    document.getElementById('pause-screen'),
    waveScreen:     document.getElementById('wave-screen'),
    gameoverScreen: document.getElementById('gameover-screen'),
    scoreDisplay:   document.getElementById('score-display'),
    waveDisplay:    document.getElementById('wave-display'),
    healthBar:      document.getElementById('health-bar'),
    healthText:     document.getElementById('health-text'),
    livesDisplay:   document.getElementById('lives-display'),
    waveScoreText:  document.getElementById('wave-score-text'),
    finalScore:     document.getElementById('final-score'),
    finalWave:      document.getElementById('final-wave'),
    finalKills:     document.getElementById('final-kills'),
    startBtn:       document.getElementById('start-btn'),
    restartBtn:     document.getElementById('restart-btn'),
};

// ========================
// GAME STATE
// ========================
const STATE = { MENU: 0, PLAYING: 1, PAUSED: 2, WAVE_COMPLETE: 3, GAME_OVER: 4 };

let gameState = STATE.MENU;
let score = 0;
let wave = 1;
let lives = 3;
let kills = 0;
let waveTimer = 0;

// ========================
// INPUT
// ========================
const keys = {};
window.addEventListener('keydown', e => {
    keys[e.code] = true;

    if (e.code === 'Space') {
        e.preventDefault();
        if (gameState === STATE.MENU) startGame();
        else if (gameState === STATE.GAME_OVER) restartGame();
    }
    if (e.code === 'KeyP' && (gameState === STATE.PLAYING || gameState === STATE.PAUSED)) {
        togglePause();
    }
});
window.addEventListener('keyup', e => { keys[e.code] = false; });

ui.startBtn.addEventListener('click', startGame);
ui.restartBtn.addEventListener('click', restartGame);

// ========================
// COLORS & CONSTANTS
// ========================
const BG = '#0a0a1a';
const ACCENT = '#00ffc8';
const PLAYER_COLOR = '#00ffc8';
const PLAYER_BULLET_COLOR = '#00ffc8';
const ENEMY_BULLET_COLOR = '#ff4757';
const EXPLOSION_COLORS = ['#ffbe76', '#ff7979', '#f0932b', '#eb4d4b', '#ffffff'];

// ========================
// STARS (Parallax background)
// ========================
class Star {
    constructor() {
        this.reset();
        this.y = Math.random() * H;
    }
    reset() {
        this.x = Math.random() * W;
        this.y = -2;
        this.size = Math.random() * 2 + 0.5;
        this.speed = this.size * 0.3 + 0.1;
        this.alpha = Math.random() * 0.6 + 0.2;
    }
    update() {
        this.y += this.speed;
        if (this.y > H) this.reset();
    }
    draw() {
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(200, 210, 255, ${this.alpha})`;
        ctx.fill();
    }
}

const stars = Array.from({ length: 120 }, () => new Star());

// ========================
// PARTICLE SYSTEM
// ========================
class Particle {
    constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.color = color || EXPLOSION_COLORS[Math.floor(Math.random() * EXPLOSION_COLORS.length)];
        const angle = Math.random() * Math.PI * 2;
        const speed = Math.random() * 4 + 1.5;
        this.vx = Math.cos(angle) * speed;
        this.vy = Math.sin(angle) * speed;
        this.life = 1;
        this.decay = Math.random() * 0.03 + 0.02;
        this.size = Math.random() * 3 + 1;
    }
    update() {
        this.x += this.vx;
        this.y += this.vy;
        this.vx *= 0.98;
        this.vy *= 0.98;
        this.life -= this.decay;
    }
    draw() {
        ctx.save();
        ctx.globalAlpha = Math.max(0, this.life);
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size * this.life, 0, Math.PI * 2);
        ctx.fillStyle = this.color;
        ctx.shadowColor = this.color;
        ctx.shadowBlur = 6;
        ctx.fill();
        ctx.restore();
    }
    get alive() { return this.life > 0; }
}

let particles = [];

function spawnExplosion(x, y, count = 20, color) {
    for (let i = 0; i < count; i++) {
        particles.push(new Particle(x, y, color));
    }
}

// ========================
// BULLET
// ========================
class Bullet {
    constructor(x, y, speed, color, isPlayer = true) {
        this.x = x;
        this.y = y;
        this.speed = speed;
        this.color = color;
        this.isPlayer = isPlayer;
        this.width = 4;
        this.height = 14;
        this.alive = true;
        this.trail = [];
    }
    update() {
        // Store trail positions
        this.trail.push({ x: this.x, y: this.y, alpha: 1 });
        if (this.trail.length > 6) this.trail.shift();
        this.trail.forEach(t => t.alpha -= 0.15);

        this.y += this.speed;
        if (this.y < -20 || this.y > H + 20) this.alive = false;
    }
    draw() {
        // Draw trail
        this.trail.forEach(t => {
            if (t.alpha <= 0) return;
            ctx.save();
            ctx.globalAlpha = t.alpha * 0.4;
            ctx.beginPath();
            ctx.arc(t.x, t.y, 2, 0, Math.PI * 2);
            ctx.fillStyle = this.color;
            ctx.fill();
            ctx.restore();
        });

        // Draw bullet with glow
        ctx.save();
        ctx.shadowColor = this.color;
        ctx.shadowBlur = 12;
        ctx.fillStyle = this.color;
        ctx.fillRect(this.x - this.width / 2, this.y - this.height / 2, this.width, this.height);

        // Core bright center
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(this.x - 1, this.y - this.height / 2 + 2, 2, this.height - 4);
        ctx.restore();
    }
    get rect() {
        return { x: this.x - this.width / 2, y: this.y - this.height / 2, w: this.width, h: this.height };
    }
}

let bullets = [];

// ========================
// PLAYER
// ========================
const player = {
    x: W / 2,
    y: H - 80,
    width: 48,
    height: 48,
    speed: 6,
    health: 100,
    maxHealth: 100,
    fireCooldown: 0,
    fireRate: 10,
    invincible: 0,
    animPhase: 0,

    reset() {
        this.x = W / 2;
        this.y = H - 80;
        this.health = 100;
        this.fireCooldown = 0;
        this.invincible = 0;
    },

    update() {
        // Movement
        if (keys['ArrowLeft'] || keys['KeyA'])  this.x = Math.max(this.width / 2, this.x - this.speed);
        if (keys['ArrowRight'] || keys['KeyD']) this.x = Math.min(W - this.width / 2, this.x + this.speed);
        if (keys['ArrowUp'] || keys['KeyW'])    this.y = Math.max(H / 2, this.y - this.speed);
        if (keys['ArrowDown'] || keys['KeyS'])  this.y = Math.min(H - this.height / 2, this.y + this.speed);

        // Fire
        if (this.fireCooldown > 0) this.fireCooldown--;
        if ((keys['Space']) && this.fireCooldown <= 0) {
            this.fireCooldown = this.fireRate;
            bullets.push(new Bullet(this.x, this.y - this.height / 2, -10, PLAYER_BULLET_COLOR, true));
        }

        if (this.invincible > 0) this.invincible--;
        this.animPhase += 0.08;
    },

    draw() {
        ctx.save();

        // Invincibility flash
        if (this.invincible > 0 && Math.floor(this.invincible / 3) % 2 === 0) {
            ctx.globalAlpha = 0.4;
        }

        // Engine glow
        const engineGlow = 4 + Math.sin(this.animPhase * 3) * 2;
        ctx.beginPath();
        ctx.arc(this.x, this.y + this.height / 2 + 4, engineGlow + 4, 0, Math.PI * 2);
        const engineGrad = ctx.createRadialGradient(
            this.x, this.y + this.height / 2 + 4, 0,
            this.x, this.y + this.height / 2 + 4, engineGlow + 8
        );
        engineGrad.addColorStop(0, 'rgba(0, 255, 200, 0.6)');
        engineGrad.addColorStop(1, 'rgba(0, 255, 200, 0)');
        ctx.fillStyle = engineGrad;
        ctx.fill();

        // Ship body — sleek triangle
        ctx.beginPath();
        ctx.moveTo(this.x, this.y - this.height / 2);           // Top point
        ctx.lineTo(this.x + this.width / 2, this.y + this.height / 2);  // Bottom right
        ctx.lineTo(this.x + 4, this.y + this.height / 3);       // Inner right
        ctx.lineTo(this.x, this.y + this.height / 2 + 4);       // Bottom center (engine)
        ctx.lineTo(this.x - 4, this.y + this.height / 3);       // Inner left
        ctx.lineTo(this.x - this.width / 2, this.y + this.height / 2);  // Bottom left
        ctx.closePath();

        const shipGrad = ctx.createLinearGradient(this.x, this.y - this.height / 2, this.x, this.y + this.height / 2);
        shipGrad.addColorStop(0, '#00ffc8');
        shipGrad.addColorStop(0.5, '#00c9a0');
        shipGrad.addColorStop(1, '#008060');
        ctx.fillStyle = shipGrad;
        ctx.shadowColor = ACCENT;
        ctx.shadowBlur = 15;
        ctx.fill();

        // Cockpit
        ctx.beginPath();
        ctx.arc(this.x, this.y - 2, 5, 0, Math.PI * 2);
        ctx.fillStyle = '#ffffff';
        ctx.shadowBlur = 8;
        ctx.fill();

        ctx.restore();
    },

    takeDamage(amount) {
        if (this.invincible > 0) return true;
        this.health = Math.max(0, this.health - amount);
        this.invincible = 30;
        spawnExplosion(this.x, this.y, 8, '#ff4757');
        if (this.health <= 0) {
            lives--;
            if (lives > 0) {
                this.health = this.maxHealth;
                this.invincible = 90;
            }
            return lives > 0;
        }
        return true;
    },

    get rect() {
        return { x: this.x - this.width / 2, y: this.y - this.height / 2, w: this.width, h: this.height };
    }
};

// ========================
// ALIEN
// ========================
class Alien {
    constructor(x, y, speedMult = 1) {
        this.x = x;
        this.y = y;
        this.width = 40;
        this.height = 36;
        this.health = 30;
        this.maxHealth = 30;
        this.baseSpeed = 1.5 * speedMult;
        this.hDir = Math.random() < 0.5 ? -1 : 1;
        this.vSpeed = 0.3 + speedMult * 0.1;
        this.fireChance = 0.003 + speedMult * 0.001;
        this.animPhase = Math.random() * Math.PI * 2;
        this.alive = true;
    }

    update() {
        this.x += this.baseSpeed * this.hDir;
        this.y += this.vSpeed;
        this.animPhase += 0.06;

        // Bounce off walls
        if (this.x - this.width / 2 <= 0 || this.x + this.width / 2 >= W) {
            this.hDir *= -1;
            this.y += 15;
        }

        // Off-screen check
        if (this.y > H + 50) this.alive = false;

        // Fire
        if (Math.random() < this.fireChance) {
            bullets.push(new Bullet(this.x, this.y + this.height / 2, 6, ENEMY_BULLET_COLOR, false));
        }
    }

    draw() {
        const pulse = 1 + Math.sin(this.animPhase) * 0.08;
        ctx.save();
        ctx.translate(this.x, this.y);
        ctx.scale(pulse, pulse);

        // Body
        ctx.beginPath();
        ctx.arc(0, -4, 14, Math.PI, 0);
        ctx.lineTo(14, 10);
        ctx.lineTo(-14, 10);
        ctx.closePath();

        const bodyGrad = ctx.createLinearGradient(0, -18, 0, 14);
        bodyGrad.addColorStop(0, '#ff6b81');
        bodyGrad.addColorStop(1, '#c0392b');
        ctx.fillStyle = bodyGrad;
        ctx.shadowColor = '#ff4757';
        ctx.shadowBlur = 10;
        ctx.fill();

        // Eyes
        ctx.shadowBlur = 0;
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(-6, -4, 3, 0, Math.PI * 2);
        ctx.arc(6, -4, 3, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#1a1a2e';
        ctx.beginPath();
        ctx.arc(-6, -4, 1.5, 0, Math.PI * 2);
        ctx.arc(6, -4, 1.5, 0, Math.PI * 2);
        ctx.fill();

        // Tentacles
        const tentacleOffset = Math.sin(this.animPhase * 2) * 3;
        ctx.strokeStyle = '#c0392b';
        ctx.lineWidth = 2;
        ctx.lineCap = 'round';

        ctx.beginPath();
        ctx.moveTo(-10, 10);
        ctx.quadraticCurveTo(-14 + tentacleOffset, 18, -8, 22);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(10, 10);
        ctx.quadraticCurveTo(14 - tentacleOffset, 18, 8, 22);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(-3, 10);
        ctx.quadraticCurveTo(-5 + tentacleOffset, 17, -2, 20);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(3, 10);
        ctx.quadraticCurveTo(5 - tentacleOffset, 17, 2, 20);
        ctx.stroke();

        // Health indicator (small bar under alien if damaged)
        if (this.health < this.maxHealth) {
            const hpRatio = this.health / this.maxHealth;
            ctx.fillStyle = 'rgba(0,0,0,0.5)';
            ctx.fillRect(-12, 16, 24, 3);
            ctx.fillStyle = hpRatio > 0.5 ? '#2ed573' : '#ff4757';
            ctx.fillRect(-12, 16, 24 * hpRatio, 3);
        }

        ctx.restore();
    }

    takeDamage(amount) {
        this.health -= amount;
        if (this.health <= 0) {
            this.alive = false;
            return false;
        }
        return true;
    }

    get rect() {
        return { x: this.x - this.width / 2, y: this.y - this.height / 2, w: this.width, h: this.height };
    }
}

let aliens = [];

// ========================
// COLLISION DETECTION
// ========================
function rectsOverlap(a, b) {
    return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

// ========================
// GAME FUNCTIONS
// ========================
function spawnWave() {
    const count = 5 + (wave - 1) * 2;
    const cols = Math.min(count, 8);
    const rows = Math.ceil(count / cols);
    const spacingX = 70;
    const spacingY = 60;
    const startX = (W - (cols - 1) * spacingX) / 2;
    const startY = 50;

    let spawned = 0;
    for (let r = 0; r < rows && spawned < count; r++) {
        for (let c = 0; c < cols && spawned < count; c++) {
            const x = startX + c * spacingX + (Math.random() - 0.5) * 10;
            const y = startY + r * spacingY + (Math.random() - 0.5) * 10;
            aliens.push(new Alien(x, y, 1 + (wave - 1) * 0.25));
            spawned++;
        }
    }
}

function startGame() {
    gameState = STATE.PLAYING;
    score = 0;
    wave = 1;
    lives = 3;
    kills = 0;
    bullets = [];
    aliens = [];
    particles = [];
    player.reset();
    spawnWave();
    showScreen('playing');
}

function restartGame() {
    startGame();
}

function togglePause() {
    if (gameState === STATE.PLAYING) {
        gameState = STATE.PAUSED;
        showScreen('pause');
    } else if (gameState === STATE.PAUSED) {
        gameState = STATE.PLAYING;
        showScreen('playing');
    }
}

function showScreen(screen) {
    ui.hud.classList.add('hidden');
    ui.menuScreen.classList.add('hidden');
    ui.pauseScreen.classList.add('hidden');
    ui.waveScreen.classList.add('hidden');
    ui.gameoverScreen.classList.add('hidden');

    switch (screen) {
        case 'menu':
            ui.menuScreen.classList.remove('hidden');
            break;
        case 'playing':
            ui.hud.classList.remove('hidden');
            break;
        case 'pause':
            ui.hud.classList.remove('hidden');
            ui.pauseScreen.classList.remove('hidden');
            break;
        case 'wave':
            ui.hud.classList.remove('hidden');
            ui.waveScreen.classList.remove('hidden');
            ui.waveScoreText.textContent = `Score: ${score}`;
            break;
        case 'gameover':
            ui.gameoverScreen.classList.remove('hidden');
            ui.finalScore.textContent = score;
            ui.finalWave.textContent = wave;
            ui.finalKills.textContent = kills;
            break;
    }
}

function updateHUD() {
    ui.scoreDisplay.textContent = score;
    ui.waveDisplay.textContent = wave;

    const hpPct = Math.max(0, player.health);
    ui.healthBar.style.width = hpPct + '%';
    ui.healthText.textContent = Math.round(hpPct) + '%';

    ui.healthBar.classList.remove('damaged', 'critical');
    if (hpPct <= 30) ui.healthBar.classList.add('critical');
    else if (hpPct <= 60) ui.healthBar.classList.add('damaged');

    let heartsStr = '';
    for (let i = 0; i < 3; i++) heartsStr += i < lives ? '♥' : '♡';
    ui.livesDisplay.textContent = heartsStr;
}

// ========================
// UPDATE
// ========================
function update() {
    if (gameState !== STATE.PLAYING && gameState !== STATE.WAVE_COMPLETE) return;

    if (gameState === STATE.WAVE_COMPLETE) {
        waveTimer--;
        if (waveTimer <= 0) {
            wave++;
            spawnWave();
            gameState = STATE.PLAYING;
            showScreen('playing');
        }
        // Still update particles/stars during wave screen
        stars.forEach(s => s.update());
        particles = particles.filter(p => { p.update(); return p.alive; });
        return;
    }

    // Update stars
    stars.forEach(s => s.update());

    // Update player
    player.update();

    // Update aliens
    aliens.forEach(a => a.update());
    aliens = aliens.filter(a => a.alive);

    // Update bullets
    bullets.forEach(b => b.update());
    bullets = bullets.filter(b => b.alive);

    // Update particles
    particles = particles.filter(p => { p.update(); return p.alive; });

    // Collision: player bullets -> aliens
    bullets.forEach(bullet => {
        if (!bullet.isPlayer || !bullet.alive) return;
        aliens.forEach(alien => {
            if (!alien.alive) return;
            if (rectsOverlap(bullet.rect, alien.rect)) {
                bullet.alive = false;
                if (!alien.takeDamage(25)) {
                    score += 100;
                    kills++;
                    spawnExplosion(alien.x, alien.y, 25);
                }
            }
        });
    });

    // Collision: enemy bullets -> player
    bullets.forEach(bullet => {
        if (bullet.isPlayer || !bullet.alive) return;
        if (rectsOverlap(bullet.rect, player.rect)) {
            bullet.alive = false;
            if (!player.takeDamage(20)) {
                gameState = STATE.GAME_OVER;
                spawnExplosion(player.x, player.y, 50);
                showScreen('gameover');
            }
        }
    });

    // Collision: aliens -> player
    aliens.forEach(alien => {
        if (!alien.alive) return;
        if (rectsOverlap(alien.rect, player.rect)) {
            alien.alive = false;
            score += 50;
            kills++;
            spawnExplosion(alien.x, alien.y, 30);
            if (!player.takeDamage(30)) {
                gameState = STATE.GAME_OVER;
                spawnExplosion(player.x, player.y, 50);
                showScreen('gameover');
            }
        }
    });

    // Clean dead
    aliens = aliens.filter(a => a.alive);
    bullets = bullets.filter(b => b.alive);

    // Wave complete check
    if (aliens.length === 0 && gameState === STATE.PLAYING) {
        gameState = STATE.WAVE_COMPLETE;
        waveTimer = 120; // ~2 seconds at 60fps
        showScreen('wave');
    }

    updateHUD();
}

// ========================
// DRAW
// ========================
function draw() {
    // Clear with background
    ctx.fillStyle = BG;
    ctx.fillRect(0, 0, W, H);

    // Subtle radial gradient overlay
    const bgGrad = ctx.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, W * 0.7);
    bgGrad.addColorStop(0, 'rgba(0, 255, 200, 0.015)');
    bgGrad.addColorStop(1, 'transparent');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Stars
    stars.forEach(s => s.draw());

    // Particles
    particles.forEach(p => p.draw());

    if (gameState === STATE.PLAYING || gameState === STATE.PAUSED || gameState === STATE.WAVE_COMPLETE) {
        // Aliens
        aliens.forEach(a => a.draw());

        // Bullets
        bullets.forEach(b => b.draw());

        // Player
        player.draw();
    }
}

// ========================
// GAME LOOP
// ========================
function gameLoop() {
    update();
    draw();
    requestAnimationFrame(gameLoop);
}

// Start!
showScreen('menu');
gameLoop();
